"""Automated tests for Muse Animation Studio Phase 1."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import cli
from project_manager import ProjectManager
from registry import AdaptiveRouter, default_muse_registry
from schemas import CharacterProfile, ContinuityState, ShotSpec
from task_orchestrator import TaskOrchestrator


class TestPhase1Foundation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.tmp.name)
        self.pm = ProjectManager(self.workspace)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_project_lifecycle_and_snapshot_rollback(self) -> None:
        cfg = self.pm.init_project("demo_anime", "Demo Anime", visual_style="cel-shaded")
        self.assertEqual(cfg.width, 1920)
        self.assertEqual(cfg.height, 1080)
        self.assertEqual(cfg.target_fps, 60)

        self.pm.add_character("demo_anime", CharacterProfile(character_id="hero", name="Aoi"))
        self.pm.add_shot("demo_anime", ShotSpec(shot_id="shot_001", order_index=1, description="Intro"))

        v1 = self.pm.create_snapshot("demo_anime", note="initial")
        self.pm.add_shot("demo_anime", ShotSpec(shot_id="shot_002", order_index=2, description="Extra"))
        self.assertEqual(len(self.pm.list_shots("demo_anime")), 2)

        self.pm.rollback_snapshot("demo_anime", v1)
        shots_after = self.pm.list_shots("demo_anime")
        self.assertEqual(len(shots_after), 1)
        self.assertEqual(shots_after[0].shot_id, "shot_001")

    def test_continuity_save_and_load(self) -> None:
        self.pm.init_project("cont_proj", "Continuity Test")
        state = ContinuityState(
            shot_id="shot_001",
            character_states={"hero": {"x": 0.4, "emotion": "focused"}},
            lighting="sunset_rim",
            end_keyframe_path="assets/keyframes/shot_001_end.png",
        )
        self.pm.save_continuity("cont_proj", state)
        loaded = self.pm.load_continuity("cont_proj", "shot_001")
        self.assertEqual(loaded.lighting, "sunset_rim")
        self.assertEqual(loaded.character_states["hero"]["emotion"], "focused")

    def test_task_isolation_and_breakpoint_resume(self) -> None:
        self.pm.init_project("queue_proj", "Queue Test")
        orch = TaskOrchestrator(self.pm.project_dir("queue_proj"))

        t1 = orch.enqueue_task("shot_001", adapter_id="muse_builtin_video")
        t2 = orch.enqueue_task("shot_002", adapter_id="muse_builtin_video")
        t3 = orch.enqueue_task("shot_003", adapter_id="procedural_ffmpeg_2d")

        orch.start_task(t1.task_id)
        orch.complete_task(t1.task_id, output_path="assets/raw_clips/shot_001.mp4")

        orch.start_task(t2.task_id, checkpoint={"step": "awaiting_render"})
        orch.fail_task(t2.task_id, "Network timeout")

        orch.start_task(t3.task_id)  # Simulated crash mid-run

        summary_before = orch.summary()
        self.assertEqual(summary_before["completed"], 1)
        self.assertEqual(summary_before["failed"], 1)
        self.assertEqual(summary_before["running"], 1)

        resumed = orch.resume_incomplete_tasks()
        self.assertEqual({t.shot_id for t in resumed}, {"shot_002", "shot_003"})
        self.assertEqual(orch.summary()["pending"], 2)
        self.assertEqual(orch.summary()["completed"], 1)

    def test_adaptive_router_filtering_and_manual_override(self) -> None:
        router = AdaptiveRouter(default_muse_registry())

        # Requires last_frame -> muse_builtin_video lacks last_frame, should be excluded
        shot_last = ShotSpec(
            shot_id="shot_lf",
            order_index=1,
            description="Transition shot",
            requires_last_frame=True,
            requires_precise_camera=True,
            requires_precise_motion=True,
        )
        decision = router.route_shot(shot_last)
        self.assertEqual(decision.selected_mode, "procedural")
        self.assertEqual(decision.selected_adapter_id, "procedural_ffmpeg_2d")
        self.assertIn("muse_builtin_video", decision.excluded_adapters)

        # Manual override
        shot_override = ShotSpec(
            shot_id="shot_ov",
            order_index=2,
            description="Forest establishing",
            manual_mode_override="procedural",
        )
        decision_ov = router.route_shot(shot_override)
        self.assertEqual(decision_ov.selected_mode, "procedural")

    def test_cli_smoke(self) -> None:
        ws = str(self.workspace)
        self.assertEqual(
            cli.main(["--workspace", ws, "init-project", "--id", "cli_p", "--title", "CLI"]),
            0,
        )
        self.assertEqual(
            cli.main([
                "--workspace", ws, "add-shot", "--project", "cli_p",
                "--id", "shot_001", "--desc", "Opening skyline", "--duration", "5.0",
            ]),
            0,
        )
        self.assertEqual(
            cli.main(["--workspace", ws, "route-shot", "--project", "cli_p", "--shot", "shot_001"]),
            0,
        )
        self.assertEqual(
            cli.main([
                "--workspace", ws, "save-continuity", "--project", "cli_p",
                "--shot", "shot_001", "--state-json", json.dumps({"lighting": "neon_night"}),
            ]),
            0,
        )


if __name__ == "__main__":
    unittest.main()
