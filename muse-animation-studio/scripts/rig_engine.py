"""Phase 6: Independent Character Skeleton, FK/IK, State Machine & Lip-Sync Engine."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


Vec3 = Tuple[float, float, float]


@dataclass
class Bone:
    name: str
    parent: Optional[str] = None
    local_pos: Vec3 = (0.0, 0.0, 0.0)
    local_rot_deg: Vec3 = (0.0, 0.0, 0.0)  # Euler XYZ in degrees
    length: float = 1.0


@dataclass
class Pose:
    root_translation: Vec3 = (0.0, 0.0, 0.0)
    bone_rotations_deg: Dict[str, Vec3] = field(default_factory=dict)
    blend_shapes: Dict[str, float] = field(default_factory=dict)


@dataclass
class Keyframe:
    time_sec: float
    pose: Pose


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_vec3(a: Vec3, b: Vec3, t: float) -> Vec3:
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


def interpolate_pose(k0: Keyframe, k1: Keyframe, time_sec: float) -> Pose:
    if k1.time_sec <= k0.time_sec:
        return k0.pose
    t = max(0.0, min(1.0, (time_sec - k0.time_sec) / (k1.time_sec - k0.time_sec)))
    return blend_poses(k0.pose, k1.pose, t)


def blend_poses(p0: Pose, p1: Pose, alpha: float) -> Pose:
    alpha = max(0.0, min(1.0, alpha))
    all_bones = set(p0.bone_rotations_deg) | set(p1.bone_rotations_deg)
    rots: Dict[str, Vec3] = {}
    for b in all_bones:
        r0 = p0.bone_rotations_deg.get(b, (0.0, 0.0, 0.0))
        r1 = p1.bone_rotations_deg.get(b, (0.0, 0.0, 0.0))
        rots[b] = lerp_vec3(r0, r1, alpha)

    all_shapes = set(p0.blend_shapes) | set(p1.blend_shapes)
    shapes = {
        s: lerp(p0.blend_shapes.get(s, 0.0), p1.blend_shapes.get(s, 0.0), alpha)
        for s in all_shapes
    }
    return Pose(
        root_translation=lerp_vec3(p0.root_translation, p1.root_translation, alpha),
        bone_rotations_deg=rots,
        blend_shapes=shapes,
    )


class Skeleton:
    """Hierarchical bone rig supporting Forward Kinematics (FK) in XY plane & 3D offsets."""

    def __init__(self) -> None:
        self.bones: Dict[str, Bone] = {}
        self.order: List[str] = []

    def add_bone(self, bone: Bone) -> None:
        self.bones[bone.name] = bone
        if bone.name not in self.order:
            self.order.append(bone.name)

    def solve_fk_2d(self, pose: Pose) -> Dict[str, Tuple[float, float, float]]:
        """Return world (x, y, world_angle_deg) for each bone tip in 2D plane."""
        world_origin: Dict[str, Tuple[float, float, float]] = {}
        world_tip: Dict[str, Tuple[float, float, float]] = {}

        for name in self.order:
            bone = self.bones[name]
            rot_z = pose.bone_rotations_deg.get(name, bone.local_rot_deg)[2]
            if bone.parent is None:
                px = pose.root_translation[0] + bone.local_pos[0]
                py = pose.root_translation[1] + bone.local_pos[1]
                p_angle = 0.0
            else:
                px, py, p_angle = world_tip[bone.parent]
                px += bone.local_pos[0]
                py += bone.local_pos[1]

            world_angle = p_angle + rot_z
            rad = math.radians(world_angle)
            tx = px + bone.length * math.cos(rad)
            ty = py + bone.length * math.sin(rad)
            world_origin[name] = (px, py, world_angle)
            world_tip[name] = (tx, ty, world_angle)

        return world_tip


def solve_ik_2bone_2d(
    l1: float,
    l2: float,
    target_x: float,
    target_y: float,
) -> Tuple[float, float]:
    """Analytical 2-bone 2D IK returning (theta1_deg, theta2_deg)."""
    dist_sq = target_x * target_x + target_y * target_y
    max_reach = l1 + l2 - 1e-6
    min_reach = abs(l1 - l2) + 1e-6
    dist = max(min_reach, min(max_reach, math.sqrt(dist_sq)))

    cos_t2 = max(-1.0, min(1.0, (dist * dist - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)))
    theta2 = math.acos(cos_t2)

    k1 = l1 + l2 * math.cos(theta2)
    k2 = l2 * math.sin(theta2)
    theta1 = math.atan2(target_y, target_x) - math.atan2(k2, k1)
    return (math.degrees(theta1), math.degrees(theta2))


class AnimationStateMachine:
    """Manages character animation states (idle/walk/attack) and transitions."""

    def __init__(self, initial_state: str = "idle") -> None:
        self.current_state = initial_state
        self.transitions: Dict[tuple[str, str], str] = {}

    def add_transition(self, from_state: str, trigger: str, to_state: str) -> None:
        self.transitions[(from_state, trigger)] = to_state

    def trigger(self, event: str) -> str:
        nxt = self.transitions.get((self.current_state, event))
        if nxt is not None:
            self.current_state = nxt
        return self.current_state


_PHONEME_TO_VISEME = {
    "A": "viseme_aa",
    "E": "viseme_eh",
    "I": "viseme_ih",
    "O": "viseme_oh",
    "U": "viseme_uh",
    "M": "viseme_mbp",
    "B": "viseme_mbp",
    "P": "viseme_mbp",
}


def text_to_viseme_weights(utterance: str) -> List[Dict[str, float]]:
    """Map simple character/phoneme tokens to blend-shape lip-sync weights."""
    frames: List[Dict[str, float]] = []
    for ch in utterance.upper():
        vis = _PHONEME_TO_VISEME.get(ch)
        if vis:
            frames.append({vis: 1.0})
        elif ch.isalpha():
            frames.append({"viseme_neutral": 0.4})
    return frames
