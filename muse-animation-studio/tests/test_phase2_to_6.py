"""Automated integration & unit tests for Muse Animation Studio Phase 2–6."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from adapters import MuseBuiltinAdapter
from continuity_engine import ContinuityEngine
from director import DirectorEngine
from post_production import PostProductionEngine
from procedural_2d import CameraMoveSpec, Procedural2DEngine
from project_manager import ProjectManager
from qc_engine import QCEngine
from registry import default_muse_registry
from rig_engine import (
    AnimationStateMachine,
    Bone,
    Keyframe,
    Pose,
    Skeleton,
    interpolate_pose,
    solve_ik_2bone_2d,
    text_to_viseme_weights,
)
from scene_exchange import export_scene_to_usda, export_skeleton_to_gltf


class TestPhase2To6(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.pm = ProjectManager(self.root)
        self.pm.init_project("anime_ep1", "Episode 1", visual_style="cyberpunk anime")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_phase2_director_script_compilation(self) -> None:
        script = """
        [SHOT] Neon alley in heavy rain
        [CHAR] Aoi, Ren
        [CAM] slow pan right
        [DUR] 3.5s
        [SHOT] Aoi draws blade
        [CHAR] Aoi
        [CAM] zoom in
        [DUR] 2.0s
        """
        director = DirectorEngine()
        plan = director.parse_script_text("anime_ep1", "Episode 1", script)
        self.assertEqual(len(plan.shots), 2)
        self.assertEqual(plan.characters_detected, ["Aoi", "Ren"])
        self.assertTrue(plan.shots[0].requires_precise_camera)
        self.assertEqual(plan.relationships[0]["relation"], "co_appears")

    def test_phase3_to_5_real_ffmpeg_pipeline(self) -> None:
        # 1. Generate a test PNG via FFmpeg
        test_png = self.root / "bg.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "testsrc2=size=1920x1080:rate=1",
                "-frames:v", "1", str(test_png),
            ],
            check=True,
            capture_output=True,
        )

        # 2. Procedural 2D camera move (Phase 3)
        proc = Procedural2DEngine()
        clip1 = self.root / "shot_001.mp4"
        proc.render_camera_move_from_image(
            test_png,
            clip1,
            duration_sec=1.2,
            camera=CameraMoveSpec(move_type="zoom_in", fps=24),
        )
        self.assertTrue(clip1.exists() and clip1.stat().st_size > 0)

        # 3. Adapter job plan (Phase 3)
        reg = default_muse_registry()
        adapter = MuseBuiltinAdapter(reg.get("muse_builtin_video"))
        director = DirectorEngine()
        plan = director.compile_beats(
            "anime_ep1",
            "Ep1",
            [{"description": "Rainy street", "characters": ["Aoi"], "continuous_from_prev": True}],
        )
        job = adapter.prepare_job(plan.shots[0])
        self.assertEqual(job.execution_kind, "muse_tool_call")

        # 4. Continuity keyframe extraction & inheritance (Phase 4)
        cont_engine = ContinuityEngine(self.pm)
        state = cont_engine.record_shot_completion(
            "anime_ep1",
            "shot_001",
            clip1,
            character_states={"Aoi": {"pose": "ready"}},
            lighting="neon_cyan",
        )
        self.assertIsNotNone(state.end_keyframe_path)
        kf_full = self.pm.project_dir("anime_ep1") / state.end_keyframe_path
        self.assertTrue(kf_full.exists() and kf_full.stat().st_size > 0)

        inherited = cont_engine.inherit_context_for_shot("anime_ep1", plan.shots[0], "shot_001")
        self.assertTrue(inherited["inherited"])
        self.assertEqual(inherited["lighting"], "neon_cyan")

        # 5. Objective QC (Phase 5)
        qc = QCEngine()
        report = qc.inspect_clip("shot_001", clip1, expected_width=1920, expected_height=1080)
        self.assertTrue(report.passed)
        self.assertEqual(report.score, 100.0)

        # 6. Post-production 1080p60 + audio + mobile 360p proxy (Phase 5)
        wav_path = self.root / "bgm.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5", str(wav_path)],
            check=True,
            capture_output=True,
        )
        post = PostProductionEngine()
        final_mp4 = self.root / "final_1080p60.mp4"
        export_res = post.concat_and_export(
            [clip1],
            final_mp4,
            target_fps=60,
            use_motion_interpolation=False,
            audio_path=wav_path,
        )
        self.assertEqual(export_res.fps_mode, "fps_resample")
        self.assertTrue(final_mp4.exists() and final_mp4.stat().st_size > 0)

        proxy_mp4 = self.root / "proxy_360p.mp4"
        post.build_mobile_proxy(final_mp4, proxy_mp4)
        self.assertTrue(proxy_mp4.exists() and proxy_mp4.stat().st_size > 0)
        self.assertLess(proxy_mp4.stat().st_size, final_mp4.stat().st_size)

    def test_phase6_rig_fk_ik_state_machine_and_gltf_usd_export(self) -> None:
        skel = Skeleton()
        skel.add_bone(Bone("root", parent=None, length=0.0))
        skel.add_bone(Bone("upper_arm", parent="root", length=1.0))
        skel.add_bone(Bone("forearm", parent="upper_arm", length=1.0))

        t1, t2 = solve_ik_2bone_2d(1.0, 1.0, 1.0, 1.0)
        pose = Pose(bone_rotations_deg={"upper_arm": (0.0, 0.0, t1), "forearm": (0.0, 0.0, t2)})
        tips = skel.solve_fk_2d(pose)
        fx, fy, _ = tips["forearm"]
        self.assertAlmostEqual(fx, 1.0, places=3)
        self.assertAlmostEqual(fy, 1.0, places=3)

        # Keyframe interpolation
        k0 = Keyframe(0.0, Pose(root_translation=(0.0, 0.0, 0.0)))
        k1 = Keyframe(2.0, Pose(root_translation=(10.0, 0.0, 0.0)))
        mid = interpolate_pose(k0, k1, 1.0)
        self.assertAlmostEqual(mid.root_translation[0], 5.0, places=4)

        # State machine & visemes
        sm = AnimationStateMachine("idle")
        sm.add_transition("idle", "move", "walk")
        self.assertEqual(sm.trigger("move"), "walk")
        vis = text_to_viseme_weights("AOI")
        self.assertEqual(len(vis), 3)

        # glTF 2.0 & USD export
        gltf_path = self.root / "rig.gltf"
        export_skeleton_to_gltf(skel, gltf_path)
        gltf_data = json.loads(gltf_path.read_text(encoding="utf-8"))
        self.assertEqual(gltf_data["asset"]["version"], "2.0")
        self.assertEqual(len(gltf_data["nodes"]), 3)

        usda_path = self.root / "scene.usda"
        export_scene_to_usda("Ep1", (0.0, 1.5, 5.0), 35.0, usda_path)
        usda_text = usda_path.read_text(encoding="utf-8")
        self.assertIn("#usda 1.0", usda_text)
        self.assertIn("MainCamera", usda_text)


if __name__ == "__main__":
    unittest.main()
