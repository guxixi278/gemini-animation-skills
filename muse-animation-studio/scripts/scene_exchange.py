"""Phase 6: glTF 2.0 & OpenUSD (.usda) Scene Exchange + Cloud Render Connector."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

from rig_engine import Skeleton


def export_skeleton_to_gltf(skeleton: Skeleton, out_gltf: str | Path) -> Path:
    """Export a Skeleton hierarchy as a valid glTF 2.0 JSON document."""
    out = Path(out_gltf)
    out.parent.mkdir(parents=True, exist_ok=True)

    name_to_idx = {name: idx for idx, name in enumerate(skeleton.order)}
    children_map: Dict[str, List[int]] = {name: [] for name in skeleton.order}
    roots: List[int] = []

    for name in skeleton.order:
        bone = skeleton.bones[name]
        idx = name_to_idx[name]
        if bone.parent is None:
            roots.append(idx)
        else:
            children_map[bone.parent].append(idx)

    nodes: List[Dict[str, Any]] = []
    for name in skeleton.order:
        bone = skeleton.bones[name]
        node: Dict[str, Any] = {
            "name": name,
            "translation": list(bone.local_pos),
        }
        if children_map[name]:
            node["children"] = children_map[name]
        nodes.append(node)

    gltf_doc = {
        "asset": {"version": "2.0", "generator": "Muse Animation Studio Phase 6"},
        "scene": 0,
        "scenes": [{"nodes": roots}],
        "nodes": nodes,
        "skins": [{"name": "CharacterRig", "joints": list(range(len(nodes)))}],
    }
    out.write_text(json.dumps(gltf_doc, indent=2), encoding="utf-8")
    return out


def export_scene_to_usda(
    project_title: str,
    camera_pos: tuple[float, float, float],
    focal_length: float,
    out_usda: str | Path,
) -> Path:
    """Export a lightweight OpenUSD ASCII (.usda) scene with camera rig."""
    out = Path(out_usda)
    out.parent.mkdir(parents=True, exist_ok=True)
    usda_text = f'''#usda 1.0
(
    defaultPrim = "World"
    doc = "{project_title}"
    upAxis = "Y"
)

def Xform "World"
{{
    def Camera "MainCamera"
    {{
        float focalLength = {focal_length:.2f}
        double3 xformOp:translate = ({camera_pos[0]}, {camera_pos[1]}, {camera_pos[2]})
        uniform token[] xformOpOrder = ["xformOp:translate"]
    }}
}}
'''
    out.write_text(usda_text, encoding="utf-8")
    return out


@dataclass
class CloudRenderJob:
    connector_name: str
    scene_file: str
    target_width: int = 1920
    target_height: int = 1080
    target_fps: int = 60
    samples: int = 64

    def to_payload(self) -> Dict[str, Any]:
        return {
            "connector": self.connector_name,
            "scene_file": self.scene_file,
            "resolution": f"{self.target_width}x{self.target_height}",
            "fps": self.target_fps,
            "samples": self.samples,
        }
