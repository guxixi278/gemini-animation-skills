"""Phase 3: Unified Provider Adapter Layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from schemas import ContinuityState, ModelCapabilityEntry, ShotSpec


@dataclass
class GenerationJobPlan:
    """Concrete execution payload prepared by an adapter."""

    adapter_id: str
    shot_id: str
    execution_kind: str  # "muse_tool_call" | "connector_http" | "local_procedural"
    prompt: str
    params: Dict[str, Any] = field(default_factory=dict)
    reference_images: list[str] = field(default_factory=list)
    first_frame_path: Optional[str] = None
    requires_external_execution: bool = True


class ProviderAdapter(ABC):
    """Base interface for all AI and procedural production adapters."""

    capability: ModelCapabilityEntry

    @abstractmethod
    def prepare_job(
        self,
        shot: ShotSpec,
        continuity: Optional[ContinuityState] = None,
    ) -> GenerationJobPlan:
        """Build a validated execution plan honoring capability constraints."""


class MuseBuiltinAdapter(ProviderAdapter):
    """Prepares structured prompts/refs for Muse's built-in media tools."""

    def __init__(self, capability: ModelCapabilityEntry) -> None:
        self.capability = capability

    def prepare_job(
        self,
        shot: ShotSpec,
        continuity: Optional[ContinuityState] = None,
    ) -> GenerationJobPlan:
        parts = [shot.description]
        if shot.action:
            parts.append(f"Action: {shot.action}")
        if shot.camera_language:
            parts.append(f"Camera: {shot.camera_language}")

        refs = list(shot.reference_assets)
        first_frame: Optional[str] = None

        if continuity is not None:
            if continuity.lighting:
                parts.append(f"Lighting: {continuity.lighting}")
            if continuity.weather:
                parts.append(f"Weather: {continuity.weather}")
            if self.capability.supports_first_frame and continuity.end_keyframe_path:
                first_frame = continuity.end_keyframe_path

        return GenerationJobPlan(
            adapter_id=self.capability.adapter_id,
            shot_id=shot.shot_id,
            execution_kind="muse_tool_call",
            prompt="; ".join(p for p in parts if p),
            params={
                "duration_sec": min(shot.duration_sec, self.capability.max_duration_sec),
                "aspect_ratio": "16:9",
            },
            reference_images=refs,
            first_frame_path=first_frame,
            requires_external_execution=True,
        )


class ConnectorAdapter(ProviderAdapter):
    """Prepares API request specs for external video/render services via Muse Connectors."""

    def __init__(self, capability: ModelCapabilityEntry, connector_name: str) -> None:
        self.capability = capability
        self.connector_name = connector_name

    def prepare_job(
        self,
        shot: ShotSpec,
        continuity: Optional[ContinuityState] = None,
    ) -> GenerationJobPlan:
        return GenerationJobPlan(
            adapter_id=self.capability.adapter_id,
            shot_id=shot.shot_id,
            execution_kind="connector_http",
            prompt=shot.description,
            params={
                "connector": self.connector_name,
                "duration_sec": min(shot.duration_sec, self.capability.max_duration_sec),
                "generation_params": shot.generation_params,
            },
            reference_images=list(shot.reference_assets),
            first_frame_path=(
                continuity.end_keyframe_path
                if continuity and self.capability.supports_first_frame
                else None
            ),
            requires_external_execution=True,
        )
