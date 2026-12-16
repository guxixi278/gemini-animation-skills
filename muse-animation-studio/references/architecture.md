# Muse Animation Studio — Architecture & Module Interface Contract (Phase 1–6)

## 1. Host Boundary Contract

Muse runs on an isolated cloud Linux VM (4 vCPU, 7.7 GiB RAM, no GPU, 150 GB persistent home volume). Android is strictly a remote control/approval/preview client.

## 2. Implemented & Verified Modules (`scripts/`)

| Phase | Module | Responsibility | External Dependency |
| :--- | :--- | :--- | :--- |
| 1 | `schemas.py` | Core dataclasses & JSON serialization | None (stdlib) |
| 1 | `project_manager.py` | Atomic persistence, snapshots, rollback | None (stdlib) |
| 1 | `task_orchestrator.py` | Shot task queue, failure isolation, resume | None (stdlib) |
| 1 | `registry.py` | Capability filtering & AdaptiveRouter | None (stdlib) |
| 2 | `director.py` | Script/beat to structured `ShotSpec` compiler | None (stdlib) |
| 3 | `adapters.py` | `MuseBuiltinAdapter` / `ConnectorAdapter` plans | Host tools / Connectors |
| 3 | `procedural_2d.py` | Deterministic 2D camera & plate generation | `ffmpeg` CLI |
| 4 | `continuity_engine.py` | Context inheritance & end-frame extraction | `ffmpeg` / `ffprobe` |
| 5 | `qc_engine.py` | Objective QC scoring & revision suggestions | `ffmpeg` / `ffprobe` |
| 5 | `post_production.py` | 1080p60 export, audio/SRT, 360p Android proxy | `ffmpeg` CLI |
| 6 | `rig_engine.py` | Skeleton, FK, 2-bone IK, blending, state machine, visemes | None (stdlib) |
| 6 | `scene_exchange.py` | glTF 2.0 (`.gltf`) & OpenUSD (`.usda`) export | None (stdlib) |
