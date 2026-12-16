"""Regression tests for the audio-preservation / amix fix in post_production.py.

Verifies with real tones: a clip carrying a 440 Hz native tone exported with
an external 880 Hz track must contain BOTH tones (mixed, not replaced), a
clip-only export must keep its native tone, and a silent clip plus external
track must fall back to the external track.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from post_production import PostProductionEngine


def _make_clip_with_tone(path: Path, freq: int, duration: float = 1.5) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24",
            "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={duration}",
            "-t", str(duration),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100",
            str(path),
        ],
        check=True, capture_output=True,
    )


def _make_silent_clip(path: Path, duration: float = 1.5) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24",
            "-t", str(duration),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an",
            str(path),
        ],
        check=True, capture_output=True,
    )


def _make_tone_wav(path: Path, freq: int, duration: float = 1.5) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", f"sine=frequency={freq}:duration={duration}",
            str(path),
        ],
        check=True, capture_output=True,
    )


def _band_mean_volume_db(video: Path, freq: int) -> float:
    """Mean volume (dB) of the audio after a narrow bandpass at `freq`."""
    res = subprocess.run(
        [
            "ffmpeg", "-i", str(video),
            "-af", f"bandpass=f={freq}:w=120,volumedetect",
            "-vn", "-f", "null", "-",
        ],
        check=False, capture_output=True, text=True,
    )
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", res.stderr or "")
    return float(m.group(1)) if m else -999.0


class TestAudioMixFix(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.post = PostProductionEngine()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_external_track_mixes_with_clip_audio(self) -> None:
        clip = self.root / "clip440.mp4"
        _make_clip_with_tone(clip, 440)
        ext = self.root / "ext880.wav"
        _make_tone_wav(ext, 880)
        out = self.root / "mixed.mp4"
        result = self.post.concat_and_export(
            [clip], out, width=320, height=180, target_fps=24, audio_path=ext
        )
        self.assertEqual(result.audio_mode, "mixed")
        self.assertGreater(_band_mean_volume_db(out, 440), -45.0)
        self.assertGreater(_band_mean_volume_db(out, 880), -45.0)

    def test_clip_only_export_keeps_native_audio(self) -> None:
        clip = self.root / "clip440.mp4"
        _make_clip_with_tone(clip, 440)
        out = self.root / "cliponly.mp4"
        result = self.post.concat_and_export(
            [clip], out, width=320, height=180, target_fps=24
        )
        self.assertEqual(result.audio_mode, "clip_only")
        self.assertGreater(_band_mean_volume_db(out, 440), -45.0)

    def test_silent_clip_falls_back_to_external(self) -> None:
        clip = self.root / "silent.mp4"
        _make_silent_clip(clip)
        ext = self.root / "ext880.wav"
        _make_tone_wav(ext, 880)
        out = self.root / "extonly.mp4"
        result = self.post.concat_and_export(
            [clip], out, width=320, height=180, target_fps=24, audio_path=ext
        )
        self.assertEqual(result.audio_mode, "external_only")
        self.assertGreater(_band_mean_volume_db(out, 880), -45.0)


if __name__ == "__main__":
    unittest.main()
