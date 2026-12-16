"""Phase 3: Procedural 2D Animation & Camera Engine powered by FFmpeg."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class CameraMoveSpec:
    move_type: str = "zoom_in"  # "static" | "zoom_in" | "zoom_out" | "pan_left" | "pan_right"
    zoom_start: float = 1.0
    zoom_end: float = 1.15
    width: int = 1920
    height: int = 1080
    fps: int = 60


class Procedural2DEngine:
    """Executes deterministic 2D camera moves and compositing via FFmpeg."""

    def __init__(self, ffmpeg_bin: str = "ffmpeg") -> None:
        self.ffmpeg_bin = ffmpeg_bin

    def render_camera_move_from_image(
        self,
        image_path: str | Path,
        output_mp4: str | Path,
        duration_sec: float,
        camera: Optional[CameraMoveSpec] = None,
    ) -> Path:
        """Animate a still image with a deterministic camera curve into 16:9 MP4."""
        cam = camera or CameraMoveSpec()
        out = Path(output_mp4)
        out.parent.mkdir(parents=True, exist_ok=True)
        total_frames = max(1, int(round(duration_sec * cam.fps)))

        if cam.move_type == "zoom_in":
            z_step = (cam.zoom_end - cam.zoom_start) / max(1, total_frames)
            z_expr = f"min({cam.zoom_end},{cam.zoom_start}+{z_step:.6f}*on)"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif cam.move_type == "zoom_out":
            z_step = (cam.zoom_end - cam.zoom_start) / max(1, total_frames)
            z_expr = f"max({cam.zoom_start},{cam.zoom_end}-{z_step:.6f}*on)"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif cam.move_type == "pan_right":
            z_expr = "1.15"
            x_expr = f"(iw-iw/zoom)*on/{max(1, total_frames)}"
            y_expr = "ih/2-(ih/zoom/2)"
        elif cam.move_type == "pan_left":
            z_expr = "1.15"
            x_expr = f"(iw-iw/zoom)*(1-on/{max(1, total_frames)})"
            y_expr = "ih/2-(ih/zoom/2)"
        else:
            z_expr = "1.0"
            x_expr = "0"
            y_expr = "0"

        vf = (
            f"scale={cam.width * 2}:{cam.height * 2}:force_original_aspect_ratio=increase,"
            f"crop={cam.width * 2}:{cam.height * 2},"
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={total_frames}:"
            f"s={cam.width}x{cam.height}:fps={cam.fps},format=yuv420p"
        )
        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-loop",
            "1",
            "-i",
            str(image_path),
            "-vf",
            vf,
            "-t",
            f"{duration_sec:.3f}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(out),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return out

    def generate_color_plate_clip(
        self,
        output_mp4: str | Path,
        duration_sec: float,
        color: str = "0x1E293B",
        width: int = 1920,
        height: int = 1080,
        fps: int = 24,
    ) -> Path:
        """Generate a clean procedural background plate clip using FFmpeg lavfi."""
        out = Path(output_mp4)
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c={color}:s={width}x{height}:r={fps}:d={duration_sec:.3f}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(out),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return out
