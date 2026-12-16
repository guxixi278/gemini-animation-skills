---
name: muse-animation-studio
description: Hybrid Adaptive Animation Engine for Muse (Phase 1–6). Orchestrates structured storyboarding, adaptive routing, procedural 2D FFmpeg camera moves, continuity keyframe extraction, objective QC, 1080p60 post-production, mobile proxy export, FK/IK rigging, and glTF/USD scene exchange.
---

# Muse Animation Studio (Phase 1–6)

Use this skill when the user wants to plan, manage, produce, QC, export, or resume a multi-shot animation project in Muse.

## Host Environment Constraints

- **Execution**: Cloud Linux VM (no GPU). Android is strictly a control/approval/preview client.
- **Persistence**: Store all project data under `~/workspace/animation-projects/<project_id>/`.
- **Media Tools**: Use Muse's built-in image/video/TTS tools for AI generation, and `ffmpeg`/`ffprobe` via bash for procedural 2D camera moves, keyframe extraction, objective QC, concatenation, audio mixing, subtitle burn-in, and 360p Android proxies.
- **External 3D / High-Cost Video**: Offload heavy 3D rendering or specialized video APIs through `~/workspace/custom-connectors/` using `ConnectorAdapter` / `CloudRenderJob`.

## Module Map (`scripts/`)

- `schemas.py` — Versioned project, shot, character, continuity, task, and capability schemas.
- `project_manager.py` — Atomic JSON persistence, snapshots, and rollback.
- `task_orchestrator.py` — Shot-level task queue, failure isolation, and breakpoint resume.
- `registry.py` — Model Capability Registry & AdaptiveRouter (with manual override).
- `director.py` — Director AI structured storyboard compiler (`compile_beats`, `parse_script_text`).
- `adapters.py` — `MuseBuiltinAdapter` and `ConnectorAdapter` execution plan builders.
- `procedural_2d.py` — Deterministic FFmpeg 2D camera moves (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`).
- `continuity_engine.py` — Cross-shot continuity inheritance & FFmpeg end-keyframe extraction.
- `qc_engine.py` — Objective FFprobe/FFmpeg QC (resolution, duration, black-frame detection, explainable score).
- `post_production.py` — 16:9 1080p60 export, audio muxing, SRT subtitles, and 360p mobile proxy.
- `rig_engine.py` — Independent 2D/3D skeleton hierarchy, FK, 2-bone IK, pose blending, state machine, and viseme lip-sync.
- `scene_exchange.py` — Valid glTF 2.0 (`.gltf`) & OpenUSD (`.usda`) exporters + `CloudRenderJob`.
- `cli.py` — Unified CLI entry point.
