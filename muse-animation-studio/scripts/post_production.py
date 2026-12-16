"""Phase 5: Post-Production, 1080p60 Export & Android Proxy Generator.

Local fix (2026-11-29, see LOCAL_PATCHES.md): clip-native audio is preserved
through normalization/export, and an external audio track is MIXED with the
clip audio (amix) instead of replacing it.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class ExportResult:
    output_path: str
    width: int
    height: int
    target_fps: int
    fps_mode: str  # "native" | "minterpolate" | "fps_resample"
    proxy_path: Optional[str] = None
    audio_mode: str = "none"  # "mixed" | "clip_only" | "external_only" | "none"


class PostProductionEngine:
    """Assembles shot clips, audio, subtitles, and mobile proxies using FFmpeg."""

    def __init__(self, ffmpeg_bin: str = "ffmpeg", ffprobe_bin: str = "ffprobe") -> None:
        self.ffmpeg_bin = ffmpeg_bin
        self.ffprobe_bin = ffprobe_bin

    def _has_audio(self, path: Path) -> bool:
        """Return True when the media file contains at least one audio stream."""
        try:
            res = subprocess.run(
                [
                    self.ffprobe_bin,
                    "-v",
                    "error",
                    "-select_streams",
                    "a",
                    "-show_entries",
                    "stream=index",
                    "-of",
                    "json",
                    str(path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            data = json.loads(res.stdout)
            return bool(data.get("streams"))
        except Exception:
            return False

    def concat_and_export(
        self,
        clip_paths: List[str | Path],
        output_mp4: str | Path,
        width: int = 1920,
        height: int = 1080,
        target_fps: int = 60,
        use_motion_interpolation: bool = False,
        audio_path: Optional[str | Path] = None,
        subtitle_srt: Optional[str | Path] = None,
        clip_audio_volume: float = 1.0,
        audio_path_volume: float = 1.0,
    ) -> ExportResult:
        if not clip_paths:
            raise ValueError("clip_paths cannot be empty.")

        out = Path(output_mp4)
        out.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            normalized: List[Path] = []
            for idx, clip in enumerate(clip_paths):
                norm_clip = tmp / f"norm_{idx:03d}.mp4"
                self._normalize_clip(Path(clip), norm_clip, width, height)
                normalized.append(norm_clip)

            concat_list = tmp / "concat.txt"
            concat_list.write_text(
                "\n".join(f"file '{p.resolve()}'" for p in normalized),
                encoding="utf-8",
            )

            merged = tmp / "merged.mp4"
            subprocess.run(
                [
                    self.ffmpeg_bin,
                    "-y",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(concat_list),
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    str(merged),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            vf_filters: List[str] = []
            if use_motion_interpolation:
                vf_filters.append(f"minterpolate=fps={target_fps}:mi_mode=mci")
                fps_mode = "minterpolate"
            else:
                vf_filters.append(f"fps={target_fps}")
                fps_mode = "fps_resample"

            if subtitle_srt is not None:
                escaped = str(Path(subtitle_srt).resolve()).replace(":", "\\:")
                vf_filters.append(f"subtitles='{escaped}'")

            merged_has_audio = self._has_audio(merged)
            any_clip_audio = any(self._has_audio(Path(c)) for c in clip_paths)
            has_external = audio_path is not None

            cmd = [self.ffmpeg_bin, "-y", "-i", str(merged)]
            if has_external:
                cmd.extend(["-i", str(audio_path)])

            filter_parts = [f"[0:v]{','.join(vf_filters)}[v]"]
            maps = ["-map", "[v]"]

            if merged_has_audio and has_external and any_clip_audio:
                # Mix clip-native audio (breathing/ambience) with the external
                # track (voice/BGM) instead of letting one replace the other.
                filter_parts.append(f"[0:a]volume={clip_audio_volume:.3f}[ac]")
                filter_parts.append(
                    f"[1:a]aresample=48000,volume={audio_path_volume:.3f}[ae]"
                )
                filter_parts.append(
                    "[ac][ae]amix=inputs=2:duration=first:normalize=0[a]"
                )
                maps.extend(["-map", "[a]"])
                audio_mode = "mixed"
            elif merged_has_audio and any_clip_audio:
                maps.extend(["-map", "0:a"])
                audio_mode = "clip_only"
            elif has_external:
                maps.extend(["-map", "1:a"])
                audio_mode = "external_only"
            else:
                audio_mode = "none"

            cmd.extend(["-filter_complex", ";".join(filter_parts)])
            cmd.extend(maps)
            cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p"])
            if audio_mode != "none":
                cmd.extend(["-c:a", "aac", "-ar", "48000"])
            if audio_mode == "external_only":
                cmd.append("-shortest")
            cmd.append(str(out))
            subprocess.run(cmd, check=True, capture_output=True, text=True)

        return ExportResult(
            output_path=str(out),
            width=width,
            height=height,
            target_fps=target_fps,
            fps_mode=fps_mode,
            audio_mode=audio_mode,
        )

    def build_mobile_proxy(
        self,
        source_mp4: str | Path,
        proxy_mp4: str | Path,
        width: int = 640,
        height: int = 360,
    ) -> Path:
        """Create a lightweight 360p proxy for low-bandwidth Android preview."""
        out = Path(proxy_mp4)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                self.ffmpeg_bin,
                "-y",
                "-i",
                str(source_mp4),
                "-vf",
                f"scale={width}:{height}",
                "-c:v",
                "libx264",
                "-crf",
                "28",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "96k",
                str(out),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return out

    def _normalize_clip(self, src: Path, dst: Path, width: int, height: int) -> None:
        """Normalize a clip to the project raster and a uniform 48 kHz AAC track.

        Clips without an audio stream get a silent stereo track so that every
        normalized clip has identical stream layout for safe concatenation.
        """
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
        )
        cmd = [self.ffmpeg_bin, "-y", "-i", str(src)]
        if self._has_audio(src):
            cmd.extend(
                [
                    "-vf",
                    vf,
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    str(dst),
                ]
            )
        else:
            cmd.extend(
                [
                    "-f",
                    "lavfi",
                    "-i",
                    "anullsrc=r=48000:cl=stereo",
                    "-vf",
                    vf,
                    "-map",
                    "0:v",
                    "-map",
                    "1:a",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-shortest",
                    str(dst),
                ]
            )
        subprocess.run(cmd, check=True, capture_output=True, text=True)
