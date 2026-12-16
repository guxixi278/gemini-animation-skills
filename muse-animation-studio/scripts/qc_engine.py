"""Phase 5: Explainable Objective Quality Control (QC) Engine."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class QCCheckItem:
    name: str
    passed: bool
    detail: str
    penalty: float = 0.0


@dataclass
class QCReport:
    shot_id: str
    video_path: str
    score: float
    passed: bool
    needs_revision: bool
    checks: List[QCCheckItem] = field(default_factory=list)
    revision_suggestions: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class QCEngine:
    """Runs objective FFprobe/FFmpeg checks and produces explainable QC scores."""

    def __init__(
        self,
        ffmpeg_bin: str = "ffmpeg",
        ffprobe_bin: str = "ffprobe",
        pass_threshold: float = 75.0,
    ) -> None:
        self.ffmpeg_bin = ffmpeg_bin
        self.ffprobe_bin = ffprobe_bin
        self.pass_threshold = pass_threshold

    def inspect_clip(
        self,
        shot_id: str,
        video_path: str | Path,
        expected_width: int = 1920,
        expected_height: int = 1080,
        expected_min_duration: float = 1.0,
    ) -> QCReport:
        path = Path(video_path)
        checks: List[QCCheckItem] = []
        suggestions: List[str] = []

        if not path.exists() or path.stat().st_size == 0:
            return QCReport(
                shot_id=shot_id,
                video_path=str(path),
                score=0.0,
                passed=False,
                needs_revision=True,
                checks=[QCCheckItem("file_exists", False, "Video file missing or empty", 100.0)],
                revision_suggestions=["Re-run shot generation; output file is missing."],
            )

        probe = self._probe_streams(path)
        v_streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
        if not v_streams:
            return QCReport(
                shot_id=shot_id,
                video_path=str(path),
                score=0.0,
                passed=False,
                needs_revision=True,
                checks=[QCCheckItem("video_stream", False, "No video stream found", 100.0)],
                revision_suggestions=["Re-encode or regenerate shot with valid H.264 video stream."],
            )

        vs = v_streams[0]
        w = int(vs.get("width", 0))
        h = int(vs.get("height", 0))
        duration = float(probe.get("format", {}).get("duration", 0.0))

        # 1. Resolution check
        res_ok = (w == expected_width and h == expected_height)
        checks.append(
            QCCheckItem(
                "resolution",
                res_ok,
                f"Measured {w}x{h} (expected {expected_width}x{expected_height})",
                0.0 if res_ok else 20.0,
            )
        )
        if not res_ok:
            suggestions.append(f"Scale/crop output to {expected_width}x{expected_height}.")

        # 2. Duration check
        dur_ok = duration >= expected_min_duration
        checks.append(
            QCCheckItem(
                "duration",
                dur_ok,
                f"Measured {duration:.2f}s (min {expected_min_duration:.2f}s)",
                0.0 if dur_ok else 25.0,
            )
        )
        if not dur_ok:
            suggestions.append("Extend clip duration or regenerate shot.")

        # 3. Black frame detection
        black_count = self._detect_black_segments(path)
        black_ok = black_count == 0
        checks.append(
            QCCheckItem(
                "black_frames",
                black_ok,
                f"Detected {black_count} black segment(s)",
                0.0 if black_ok else 25.0,
            )
        )
        if not black_ok:
            suggestions.append("Trim black frames or regenerate shot.")

        score = max(0.0, 100.0 - sum(c.penalty for c in checks))
        passed = score >= self.pass_threshold
        return QCReport(
            shot_id=shot_id,
            video_path=str(path),
            score=score,
            passed=passed,
            needs_revision=not passed,
            checks=checks,
            revision_suggestions=suggestions,
            metadata={"width": w, "height": h, "duration": duration},
        )

    def _probe_streams(self, path: Path) -> Dict[str, Any]:
        cmd = [
            self.ffprobe_bin,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
        res = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return json.loads(res.stdout)

    def _detect_black_segments(self, path: Path) -> int:
        cmd = [
            self.ffmpeg_bin,
            "-i",
            str(path),
            "-vf",
            "blackdetect=d=0.1:pic_th=0.98",
            "-an",
            "-f",
            "null",
            "-",
        ]
        res = subprocess.run(cmd, check=False, capture_output=True, text=True)
        return len(re.findall(r"black_start:", res.stderr or ""))
