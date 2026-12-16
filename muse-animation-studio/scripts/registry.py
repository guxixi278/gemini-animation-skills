"""Model Capability Registry & Adaptive Router (Phase 1 foundation)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from schemas import ModelCapabilityEntry, ShotSpec


@dataclass
class RoutingDecision:
    shot_id: str
    selected_mode: str
    selected_adapter_id: Optional[str]
    reason: str
    excluded_adapters: Dict[str, str]


class ModelRegistry:
    """Registry of verified model/procedural adapters and their real capabilities."""

    def __init__(self) -> None:
        self._entries: Dict[str, ModelCapabilityEntry] = {}

    def register(self, entry: ModelCapabilityEntry) -> None:
        self._entries[entry.adapter_id] = entry

    def get(self, adapter_id: str) -> ModelCapabilityEntry:
        if adapter_id not in self._entries:
            raise KeyError(f"Adapter '{adapter_id}' is not registered.")
        return self._entries[adapter_id]

    def list_all(self) -> List[ModelCapabilityEntry]:
        return list(self._entries.values())

    def filter_for_shot(self, shot: ShotSpec) -> tuple[List[ModelCapabilityEntry], Dict[str, str]]:
        """Exclude any adapter that lacks required capabilities or duration support."""
        capable: List[ModelCapabilityEntry] = []
        excluded: Dict[str, str] = {}

        for entry in self._entries.values():
            if shot.duration_sec > entry.max_duration_sec:
                excluded[entry.adapter_id] = (
                    f"duration {shot.duration_sec}s exceeds max {entry.max_duration_sec}s"
                )
                continue
            if shot.requires_first_frame and not entry.supports_first_frame:
                excluded[entry.adapter_id] = "missing first_frame support"
                continue
            if shot.requires_last_frame and not entry.supports_last_frame:
                excluded[entry.adapter_id] = "missing last_frame support"
                continue
            if shot.requires_character_ref and not entry.supports_character_ref:
                excluded[entry.adapter_id] = "missing character_ref support"
                continue
            capable.append(entry)

        return capable, excluded


def default_muse_registry() -> ModelRegistry:
    """Create registry reflecting Muse's verified baseline capabilities."""
    reg = ModelRegistry()
    reg.register(
        ModelCapabilityEntry(
            adapter_id="muse_builtin_video",
            display_name="Muse Built-in Video Generator",
            provider_type="muse_builtin",
            supports_text_to_video=True,
            supports_image_to_video=True,
            supports_first_frame=True,
            supports_last_frame=False,
            supports_character_ref=True,
            max_duration_sec=10.0,
            native_fps=24,
            cost_tier=3,
            tested_status="verified",
        )
    )
    reg.register(
        ModelCapabilityEntry(
            adapter_id="procedural_ffmpeg_2d",
            display_name="Procedural Python + FFmpeg 2D Compositor",
            provider_type="procedural_local",
            supports_first_frame=True,
            supports_last_frame=True,
            supports_multi_keyframe=True,
            supports_character_ref=True,
            supports_scene_ref=True,
            supports_video_edit=True,
            max_duration_sec=600.0,
            native_fps=60,
            cost_tier=1,
            tested_status="verified",
        )
    )
    return reg


class AdaptiveRouter:
    """Selects production mode (ai_video / procedural / hybrid) and capable adapter."""

    def __init__(self, registry: ModelRegistry) -> None:
        self.registry = registry

    def route_shot(self, shot: ShotSpec) -> RoutingDecision:
        capable, excluded = self.registry.filter_for_shot(shot)

        if shot.manual_mode_override is not None:
            mode = shot.manual_mode_override
            reason = f"Manual override selected '{mode}'."
        elif shot.requires_precise_camera and shot.requires_precise_motion and not shot.characters:
            mode = "procedural"
            reason = "Precise camera and motion without character generation favors procedural."
        elif shot.requires_precise_motion or shot.requires_character_ref or shot.requires_precise_camera:
            mode = "hybrid"
            reason = "Combines AI visual generation with procedural motion/camera/compositing control."
        else:
            mode = "ai_video"
            reason = "General establishing/environment shot suited for AI video generation."

        selected_adapter: Optional[str] = None
        if mode == "procedural":
            proc = [e for e in capable if e.provider_type == "procedural_local"]
            if proc:
                selected_adapter = proc[0].adapter_id
        else:
            ai = [e for e in capable if e.provider_type != "procedural_local"]
            if ai:
                # Prefer verified adapters with lowest cost tier
                ai.sort(key=lambda e: (e.tested_status != "verified", e.cost_tier))
                selected_adapter = ai[0].adapter_id
            elif capable:
                selected_adapter = capable[0].adapter_id

        return RoutingDecision(
            shot_id=shot.shot_id,
            selected_mode=mode,
            selected_adapter_id=selected_adapter,
            reason=reason,
            excluded_adapters=excluded,
        )
