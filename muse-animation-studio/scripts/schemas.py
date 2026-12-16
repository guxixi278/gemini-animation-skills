"""Core data schemas for Muse Animation Studio (Phase 1)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


SCHEMA_VERSION = "1.0.0"

VALID_PRODUCTION_MODES = ("ai_video", "procedural", "hybrid")
VALID_TASK_STATUSES = ("pending", "running", "completed", "failed", "needs_revision")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ProjectConfig:
    project_id: str
    title: str
    schema_version: str = SCHEMA_VERSION
    aspect_ratio: str = "16:9"
    width: int = 1920
    height: int = 1080
    target_fps: int = 60
    visual_style: str = ""
    world_lore: str = ""
    active_snapshot: Optional[str] = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectConfig":
        return cls(**data)


@dataclass
class CharacterProfile:
    character_id: str
    name: str
    description: str = ""
    outfit: str = ""
    reference_images: List[str] = field(default_factory=list)
    voice_profile: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CharacterProfile":
        return cls(**data)


@dataclass
class ShotSpec:
    shot_id: str
    order_index: int
    description: str
    duration_sec: float = 4.0
    characters: List[str] = field(default_factory=list)
    environment_id: str = ""
    action: str = ""
    camera_language: str = ""
    reference_assets: List[str] = field(default_factory=list)
    production_mode: str = "hybrid"
    manual_mode_override: Optional[str] = None
    model_adapter: Optional[str] = None
    generation_params: Dict[str, Any] = field(default_factory=dict)
    quality_score: Optional[float] = None
    revision_notes: List[str] = field(default_factory=list)
    # Requirements used by AdaptiveRouter for capability filtering
    requires_first_frame: bool = False
    requires_last_frame: bool = False
    requires_character_ref: bool = False
    requires_precise_camera: bool = False
    requires_precise_motion: bool = False

    def __post_init__(self) -> None:
        if self.production_mode not in VALID_PRODUCTION_MODES:
            raise ValueError(
                f"Invalid production_mode '{self.production_mode}'. "
                f"Expected one of {VALID_PRODUCTION_MODES}."
            )
        if self.manual_mode_override is not None and self.manual_mode_override not in VALID_PRODUCTION_MODES:
            raise ValueError(
                f"Invalid manual_mode_override '{self.manual_mode_override}'. "
                f"Expected one of {VALID_PRODUCTION_MODES}."
            )
        if self.duration_sec <= 0:
            raise ValueError("duration_sec must be positive.")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ShotSpec":
        return cls(**data)


@dataclass
class ContinuityState:
    shot_id: str
    character_states: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    scene_state: Dict[str, Any] = field(default_factory=dict)
    lighting: str = ""
    weather: str = ""
    end_keyframe_path: Optional[str] = None
    important_elements: List[str] = field(default_factory=list)
    updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContinuityState":
        return cls(**data)


@dataclass
class TaskRecord:
    task_id: str
    shot_id: str
    task_type: str = "produce_shot"
    status: str = "pending"
    adapter_id: Optional[str] = None
    attempts: int = 0
    error_message: Optional[str] = None
    output_path: Optional[str] = None
    checkpoint: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def __post_init__(self) -> None:
        if self.status not in VALID_TASK_STATUSES:
            raise ValueError(
                f"Invalid task status '{self.status}'. "
                f"Expected one of {VALID_TASK_STATUSES}."
            )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaskRecord":
        return cls(**data)


@dataclass
class ModelCapabilityEntry:
    adapter_id: str
    display_name: str
    provider_type: str  # "muse_builtin" | "connector_api" | "procedural_local"
    supports_text_to_video: bool = False
    supports_image_to_video: bool = False
    supports_first_frame: bool = False
    supports_last_frame: bool = False
    supports_multi_keyframe: bool = False
    supports_character_ref: bool = False
    supports_scene_ref: bool = False
    supports_video_edit: bool = False
    max_duration_sec: float = 5.0
    native_fps: int = 24
    cost_tier: int = 2  # 1 (low) to 5 (high)
    tested_status: str = "untested"  # "untested" | "verified" | "degraded"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModelCapabilityEntry":
        return cls(**data)
