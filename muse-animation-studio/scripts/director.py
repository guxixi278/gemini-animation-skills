"""Phase 2: Director AI & Structured Storyboard Compiler."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from schemas import ShotSpec


@dataclass
class StoryboardPlan:
    project_id: str
    title: str
    characters_detected: List[str]
    relationships: List[Dict[str, str]]
    shots: List[ShotSpec]
    style_guidelines: str = ""
    warnings: List[str] = field(default_factory=list)


_BEAT_RE = re.compile(
    r"^\[(?P<tag>[A-Z_]+)\]\s*(?P<body>.+)$"
)


class DirectorEngine:
    """Compiles structured scene beats or script text into ShotSpec timelines."""

    def compile_beats(
        self,
        project_id: str,
        title: str,
        beats: List[Dict[str, object]],
        style_guidelines: str = "",
    ) -> StoryboardPlan:
        shots: List[ShotSpec] = []
        chars_seen: List[str] = []
        warnings: List[str] = []

        for idx, beat in enumerate(beats, start=1):
            shot_id = str(beat.get("shot_id") or f"shot_{idx:03d}")
            desc = str(beat.get("description") or "").strip()
            if not desc:
                warnings.append(f"{shot_id}: empty description")
            duration = float(beat.get("duration_sec", 4.0))
            chars = [str(c) for c in beat.get("characters", [])]
            for c in chars:
                if c not in chars_seen:
                    chars_seen.append(c)

            action = str(beat.get("action", ""))
            cam = str(beat.get("camera_language", "medium shot"))
            env = str(beat.get("environment_id", ""))
            mode = str(beat.get("production_mode", "hybrid"))
            req_char_ref = bool(chars)
            req_cam = any(
                kw in cam.lower()
                for kw in ("pan", "zoom", "track", "dolly", "orbit", "推", "拉", "摇", "移")
            )
            req_motion = bool(beat.get("requires_precise_motion", False))

            shots.append(
                ShotSpec(
                    shot_id=shot_id,
                    order_index=idx,
                    description=desc,
                    duration_sec=duration,
                    characters=chars,
                    environment_id=env,
                    action=action,
                    camera_language=cam,
                    production_mode=mode,
                    requires_character_ref=req_char_ref,
                    requires_precise_camera=req_cam,
                    requires_precise_motion=req_motion,
                    requires_first_frame=idx > 1 and bool(beat.get("continuous_from_prev", False)),
                )
            )

        relationships = self._infer_cooccurrence_relationships(shots)
        return StoryboardPlan(
            project_id=project_id,
            title=title,
            characters_detected=chars_seen,
            relationships=relationships,
            shots=shots,
            style_guidelines=style_guidelines,
            warnings=warnings,
        )

    def parse_script_text(
        self,
        project_id: str,
        title: str,
        script_text: str,
        default_duration: float = 4.0,
    ) -> StoryboardPlan:
        """Parse simple tagged script blocks ([SHOT], [CHAR], [CAM], [ACTION], [DUR]) into beats."""
        beats: List[Dict[str, object]] = []
        current: Optional[Dict[str, object]] = None

        for raw_line in script_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            m = _BEAT_RE.match(line)
            if not m:
                if current is not None:
                    current["description"] = f"{current['description']} {line}".strip()
                continue
            tag = m.group("tag")
            body = m.group("body").strip()
            if tag == "SHOT":
                if current is not None:
                    beats.append(current)
                current = {
                    "description": body,
                    "duration_sec": default_duration,
                    "characters": [],
                }
            elif current is not None:
                if tag == "CHAR":
                    current["characters"] = [c.strip() for c in body.split(",") if c.strip()]
                elif tag == "CAM":
                    current["camera_language"] = body
                elif tag == "ACTION":
                    current["action"] = body
                elif tag == "ENV":
                    current["environment_id"] = body
                elif tag == "DUR":
                    current["duration_sec"] = float(body.rstrip("s"))
                elif tag == "MODE":
                    current["production_mode"] = body

        if current is not None:
            beats.append(current)

        return self.compile_beats(project_id, title, beats)

    @staticmethod
    def _infer_cooccurrence_relationships(shots: List[ShotSpec]) -> List[Dict[str, str]]:
        pairs: set[tuple[str, str]] = set()
        for shot in shots:
            chars = sorted(set(shot.characters))
            for i in range(len(chars)):
                for j in range(i + 1, len(chars)):
                    pairs.add((chars[i], chars[j]))
        return [{"char_a": a, "char_b": b, "relation": "co_appears"} for a, b in sorted(pairs)]
