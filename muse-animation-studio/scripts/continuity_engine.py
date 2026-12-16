"""Phase 4: Continuity Engine & Keyframe Extraction."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

from project_manager import ProjectManager
from schemas import ContinuityState, ShotSpec


class ContinuityEngine:
    """Manages cross-shot continuity state and extracts boundary keyframes via FFmpeg."""

    def __init__(
        self,
        project_manager: ProjectManager,
        ffmpeg_bin: str = "ffmpeg",
        ffprobe_bin: str = "ffprobe",
    ) -> None:
        self.pm = project_manager
        self.ffmpeg_bin = ffmpeg_bin
        self.ffprobe_bin = ffprobe_bin

    def extract_end_keyframe(self, video_path: str | Path, out_png: str | Path) -> Path:
        """Extract the final frame of a video clip as a PNG reference."""
        out = Path(out_png)
        out.parent.mkdir(parents=True, exist_ok=True)
        duration = self._probe_duration(video_path)
        seek_pos = max(0.0, duration - 0.08)
        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-ss",
            f"{seek_pos:.3f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            str(out),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return out

    def _probe_duration(self, video_path: str | Path) -> float:
        cmd = [
            self.ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video_path),
        ]
        res = subprocess.run(cmd, check=True, capture_output=True, text=True)
        data = json.loads(res.stdout)
        return float(data["format"]["duration"])

    def inherit_context_for_shot(
        self,
        project_id: str,
        current_shot: ShotSpec,
        prev_shot_id: Optional[str],
    ) -> Dict[str, Any]:
        """Load previous shot's continuity state and build constraints for the current shot."""
        if not prev_shot_id:
            return {"inherited": False}

        prev_state = self.pm.load_continuity(project_id, prev_shot_id)
        relevant_chars = {
            cid: prev_state.character_states[cid]
            for cid in current_shot.characters
            if cid in prev_state.character_states
        }
        return {
            "inherited": True,
            "from_shot_id": prev_shot_id,
            "lighting": prev_state.lighting,
            "weather": prev_state.weather,
            "scene_state": prev_state.scene_state,
            "character_states": relevant_chars,
            "end_keyframe_path": prev_state.end_keyframe_path,
        }

    def record_shot_completion(
        self,
        project_id: str,
        shot_id: str,
        video_path: str | Path,
        character_states: Optional[Dict[str, Dict[str, Any]]] = None,
        lighting: str = "",
        weather: str = "",
    ) -> ContinuityState:
        pdir = self.pm.project_dir(project_id)
        kf_path = pdir / "assets" / "keyframes" / f"{shot_id}_end.png"
        self.extract_end_keyframe(video_path, kf_path)
        state = ContinuityState(
            shot_id=shot_id,
            character_states=character_states or {},
            lighting=lighting,
            weather=weather,
            end_keyframe_path=str(kf_path.relative_to(pdir)),
        )
        self.pm.save_continuity(project_id, state)
        return state
