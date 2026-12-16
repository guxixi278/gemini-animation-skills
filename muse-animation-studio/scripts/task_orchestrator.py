"""Shot-level task orchestrator with failure isolation and breakpoint resume."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from project_manager import atomic_write_json, read_json
from schemas import TaskRecord, utc_now_iso


class TaskOrchestrator:
    """Persists shot-level tasks to tasks/queue.json for async & resume support."""

    def __init__(self, project_dir: str | Path) -> None:
        self.project_dir = Path(project_dir)
        self.queue_path = self.project_dir / "tasks" / "queue.json"
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_queue(self) -> Dict[str, TaskRecord]:
        if not self.queue_path.exists():
            return {}
        raw = read_json(self.queue_path)
        return {tid: TaskRecord.from_dict(item) for tid, item in raw.get("tasks", {}).items()}

    def _save_queue(self, tasks: Dict[str, TaskRecord]) -> None:
        atomic_write_json(
            self.queue_path,
            {
                "updated_at": utc_now_iso(),
                "tasks": {tid: task.to_dict() for tid, task in tasks.items()},
            },
        )

    def enqueue_task(
        self,
        shot_id: str,
        task_type: str = "produce_shot",
        adapter_id: Optional[str] = None,
    ) -> TaskRecord:
        tasks = self._load_queue()
        task_id = f"task_{shot_id}_{uuid.uuid4().hex[:8]}"
        record = TaskRecord(
            task_id=task_id,
            shot_id=shot_id,
            task_type=task_type,
            status="pending",
            adapter_id=adapter_id,
        )
        tasks[task_id] = record
        self._save_queue(tasks)
        return record

    def start_task(self, task_id: str, checkpoint: Optional[Dict[str, Any]] = None) -> TaskRecord:
        tasks = self._load_queue()
        if task_id not in tasks:
            raise KeyError(f"Task '{task_id}' not found.")
        rec = tasks[task_id]
        rec.status = "running"
        rec.attempts += 1
        rec.error_message = None
        if checkpoint:
            rec.checkpoint.update(checkpoint)
        rec.updated_at = utc_now_iso()
        self._save_queue(tasks)
        return rec

    def complete_task(self, task_id: str, output_path: Optional[str] = None) -> TaskRecord:
        tasks = self._load_queue()
        if task_id not in tasks:
            raise KeyError(f"Task '{task_id}' not found.")
        rec = tasks[task_id]
        rec.status = "completed"
        rec.output_path = output_path
        rec.updated_at = utc_now_iso()
        self._save_queue(tasks)
        return rec

    def fail_task(self, task_id: str, error_message: str) -> TaskRecord:
        tasks = self._load_queue()
        if task_id not in tasks:
            raise KeyError(f"Task '{task_id}' not found.")
        rec = tasks[task_id]
        rec.status = "failed"
        rec.error_message = error_message
        rec.updated_at = utc_now_iso()
        self._save_queue(tasks)
        return rec

    def retry_task(self, task_id: str) -> TaskRecord:
        tasks = self._load_queue()
        if task_id not in tasks:
            raise KeyError(f"Task '{task_id}' not found.")
        rec = tasks[task_id]
        rec.status = "pending"
        rec.error_message = None
        rec.updated_at = utc_now_iso()
        self._save_queue(tasks)
        return rec

    def list_tasks(self, status: Optional[str] = None) -> List[TaskRecord]:
        tasks = list(self._load_queue().values())
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        tasks.sort(key=lambda t: t.created_at)
        return tasks

    def resume_incomplete_tasks(self) -> List[TaskRecord]:
        """Reset interrupted 'running' or 'failed' tasks back to 'pending' for recovery."""
        tasks = self._load_queue()
        resumed: List[TaskRecord] = []
        for rec in tasks.values():
            if rec.status in ("running", "failed", "needs_revision"):
                rec.status = "pending"
                rec.updated_at = utc_now_iso()
                resumed.append(rec)
            elif rec.status == "pending":
                resumed.append(rec)
        self._save_queue(tasks)
        resumed.sort(key=lambda t: t.created_at)
        return resumed

    def summary(self) -> Dict[str, int]:
        tasks = self._load_queue().values()
        counts = {"pending": 0, "running": 0, "completed": 0, "failed": 0, "needs_revision": 0}
        for t in tasks:
            counts[t.status] = counts.get(t.status, 0) + 1
        return counts
