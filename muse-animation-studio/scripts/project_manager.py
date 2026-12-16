"""Atomic project, asset, continuity, and snapshot persistence manager."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from schemas import (
    CharacterProfile,
    ContinuityState,
    ProjectConfig,
    ShotSpec,
    utc_now_iso,
)


PROJECT_SUBDIRS = (
    "characters",
    "environments",
    "storyboard",
    "continuity",
    "tasks",
    "assets/keyframes",
    "assets/raw_clips",
    "assets/audio",
    "assets/final",
    "snapshots",
)


def atomic_write_json(target_path: Path, payload: Dict[str, Any]) -> None:
    """Write JSON atomically via temp file + os.replace to prevent corruption."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{target_path.name}.",
        suffix=".tmp",
        dir=str(target_path.parent),
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target_path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


class ProjectManager:
    """Manages persistent animation project directories under a root workspace."""

    def __init__(self, workspace_root: str | Path | None = None) -> None:
        if workspace_root is None:
            workspace_root = Path.home() / "workspace" / "animation-projects"
        self.workspace_root = Path(workspace_root)

    def project_dir(self, project_id: str) -> Path:
        return self.workspace_root / project_id

    def init_project(
        self,
        project_id: str,
        title: str,
        visual_style: str = "",
        world_lore: str = "",
    ) -> ProjectConfig:
        pdir = self.project_dir(project_id)
        if (pdir / "project.json").exists():
            raise FileExistsError(f"Project '{project_id}' already exists at {pdir}")

        for rel in PROJECT_SUBDIRS:
            (pdir / rel).mkdir(parents=True, exist_ok=True)

        config = ProjectConfig(
            project_id=project_id,
            title=title,
            visual_style=visual_style,
            world_lore=world_lore,
        )
        atomic_write_json(pdir / "project.json", config.to_dict())
        return config

    def load_project(self, project_id: str) -> ProjectConfig:
        cfg_path = self.project_dir(project_id) / "project.json"
        if not cfg_path.exists():
            raise FileNotFoundError(f"Project '{project_id}' not found.")
        return ProjectConfig.from_dict(read_json(cfg_path))

    def save_project(self, config: ProjectConfig) -> None:
        config.updated_at = utc_now_iso()
        atomic_write_json(
            self.project_dir(config.project_id) / "project.json",
            config.to_dict(),
        )

    def add_character(self, project_id: str, profile: CharacterProfile) -> Path:
        self.load_project(project_id)
        out = self.project_dir(project_id) / "characters" / f"{profile.character_id}.json"
        atomic_write_json(out, profile.to_dict())
        return out

    def get_character(self, project_id: str, character_id: str) -> CharacterProfile:
        path = self.project_dir(project_id) / "characters" / f"{character_id}.json"
        if not path.exists():
            raise FileNotFoundError(f"Character '{character_id}' not found.")
        return CharacterProfile.from_dict(read_json(path))

    def add_shot(self, project_id: str, shot: ShotSpec) -> Path:
        self.load_project(project_id)
        out = self.project_dir(project_id) / "storyboard" / f"{shot.shot_id}.json"
        atomic_write_json(out, shot.to_dict())
        return out

    def get_shot(self, project_id: str, shot_id: str) -> ShotSpec:
        path = self.project_dir(project_id) / "storyboard" / f"{shot_id}.json"
        if not path.exists():
            raise FileNotFoundError(f"Shot '{shot_id}' not found.")
        return ShotSpec.from_dict(read_json(path))

    def list_shots(self, project_id: str) -> List[ShotSpec]:
        sdir = self.project_dir(project_id) / "storyboard"
        shots = [ShotSpec.from_dict(read_json(p)) for p in sorted(sdir.glob("*.json"))]
        shots.sort(key=lambda s: s.order_index)
        return shots

    def save_continuity(self, project_id: str, state: ContinuityState) -> Path:
        self.load_project(project_id)
        state.updated_at = utc_now_iso()
        out = self.project_dir(project_id) / "continuity" / f"{state.shot_id}.json"
        atomic_write_json(out, state.to_dict())
        return out

    def load_continuity(self, project_id: str, shot_id: str) -> ContinuityState:
        path = self.project_dir(project_id) / "continuity" / f"{shot_id}.json"
        if not path.exists():
            raise FileNotFoundError(f"Continuity state for '{shot_id}' not found.")
        return ContinuityState.from_dict(read_json(path))

    def create_snapshot(self, project_id: str, note: str = "") -> str:
        config = self.load_project(project_id)
        pdir = self.project_dir(project_id)
        existing = sorted((pdir / "snapshots").glob("v*"))
        version_id = f"v{len(existing) + 1:04d}"
        snap_dir = pdir / "snapshots" / version_id
        snap_dir.mkdir(parents=True, exist_ok=True)

        for folder in ("characters", "environments", "storyboard", "continuity", "tasks"):
            src = pdir / folder
            if src.exists():
                shutil.copytree(src, snap_dir / folder, dirs_exist_ok=True)
        shutil.copy2(pdir / "project.json", snap_dir / "project.json")
        atomic_write_json(
            snap_dir / "snapshot_meta.json",
            {"version_id": version_id, "note": note, "created_at": utc_now_iso()},
        )
        config.active_snapshot = version_id
        self.save_project(config)
        return version_id

    def rollback_snapshot(self, project_id: str, version_id: str) -> None:
        pdir = self.project_dir(project_id)
        snap_dir = pdir / "snapshots" / version_id
        if not snap_dir.exists():
            raise FileNotFoundError(f"Snapshot '{version_id}' not found.")

        for folder in ("characters", "environments", "storyboard", "continuity", "tasks"):
            dst = pdir / folder
            if dst.exists():
                shutil.rmtree(dst)
            src = snap_dir / folder
            if src.exists():
                shutil.copytree(src, dst)

        shutil.copy2(snap_dir / "project.json", pdir / "project.json")
        config = self.load_project(project_id)
        config.active_snapshot = version_id
        self.save_project(config)
