"""CLI entry point for Muse Animation Studio (Phase 1)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from project_manager import ProjectManager
from registry import AdaptiveRouter, default_muse_registry
from schemas import CharacterProfile, ContinuityState, ShotSpec
from task_orchestrator import TaskOrchestrator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="muse-animation-studio")
    parser.add_argument(
        "--workspace",
        default=None,
        help="Root directory for animation projects (default: ~/workspace/animation-projects)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-project")
    p_init.add_argument("--id", required=True)
    p_init.add_argument("--title", required=True)
    p_init.add_argument("--style", default="")

    p_char = sub.add_parser("add-character")
    p_char.add_argument("--project", required=True)
    p_char.add_argument("--id", required=True)
    p_char.add_argument("--name", required=True)
    p_char.add_argument("--desc", default="")

    p_shot = sub.add_parser("add-shot")
    p_shot.add_argument("--project", required=True)
    p_shot.add_argument("--id", required=True)
    p_shot.add_argument("--order", type=int, default=1)
    p_shot.add_argument("--desc", required=True)
    p_shot.add_argument("--duration", type=float, default=4.0)
    p_shot.add_argument("--mode", default="hybrid")
    p_shot.add_argument("--manual-override", default=None)

    p_route = sub.add_parser("route-shot")
    p_route.add_argument("--project", required=True)
    p_route.add_argument("--shot", required=True)

    p_cont = sub.add_parser("save-continuity")
    p_cont.add_argument("--project", required=True)
    p_cont.add_argument("--shot", required=True)
    p_cont.add_argument("--state-json", required=True)

    p_enq = sub.add_parser("enqueue-shot")
    p_enq.add_argument("--project", required=True)
    p_enq.add_argument("--shot", required=True)
    p_enq.add_argument("--adapter", default=None)

    p_stat = sub.add_parser("task-status")
    p_stat.add_argument("--project", required=True)

    p_res = sub.add_parser("resume")
    p_res.add_argument("--project", required=True)

    p_snap = sub.add_parser("snapshot")
    p_snap.add_argument("--project", required=True)
    p_snap.add_argument("--note", default="")

    p_roll = sub.add_parser("rollback")
    p_roll.add_argument("--project", required=True)
    p_roll.add_argument("--version", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    pm = ProjectManager(args.workspace)

    if args.command == "init-project":
        cfg = pm.init_project(args.id, args.title, visual_style=args.style)
        print(json.dumps(cfg.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "add-character":
        prof = CharacterProfile(character_id=args.id, name=args.name, description=args.desc)
        path = pm.add_character(args.project, prof)
        print(json.dumps({"saved": str(path)}, ensure_ascii=False))
        return 0

    if args.command == "add-shot":
        shot = ShotSpec(
            shot_id=args.id,
            order_index=args.order,
            description=args.desc,
            duration_sec=args.duration,
            production_mode=args.mode,
            manual_mode_override=args.manual_override,
        )
        path = pm.add_shot(args.project, shot)
        print(json.dumps({"saved": str(path)}, ensure_ascii=False))
        return 0

    if args.command == "route-shot":
        shot = pm.get_shot(args.project, args.shot)
        router = AdaptiveRouter(default_muse_registry())
        decision = router.route_shot(shot)
        print(json.dumps(decision.__dict__, ensure_ascii=False, indent=2))
        return 0

    if args.command == "save-continuity":
        payload = json.loads(args.state_json)
        state = ContinuityState(shot_id=args.shot, **payload)
        path = pm.save_continuity(args.project, state)
        print(json.dumps({"saved": str(path)}, ensure_ascii=False))
        return 0

    if args.command == "enqueue-shot":
        orch = TaskOrchestrator(pm.project_dir(args.project))
        rec = orch.enqueue_task(args.shot, adapter_id=args.adapter)
        print(json.dumps(rec.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "task-status":
        orch = TaskOrchestrator(pm.project_dir(args.project))
        print(json.dumps(orch.summary(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "resume":
        orch = TaskOrchestrator(pm.project_dir(args.project))
        resumed = [t.to_dict() for t in orch.resume_incomplete_tasks()]
        print(json.dumps({"resumed_count": len(resumed), "tasks": resumed}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "snapshot":
        vid = pm.create_snapshot(args.project, note=args.note)
        print(json.dumps({"snapshot_id": vid}, ensure_ascii=False))
        return 0

    if args.command == "rollback":
        pm.rollback_snapshot(args.project, args.version)
        print(json.dumps({"rolled_back_to": args.version}, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
