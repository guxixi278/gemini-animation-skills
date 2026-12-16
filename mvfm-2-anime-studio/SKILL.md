---
name: mvfm-2-anime-studio
description: Upgrade and operate Muse toward high-precision 2D Japanese anime film generation under MVFM 2.0. Use when working on MVFM 2.0 visual fidelity (line art, cel shading, multi-plane background art, lighting, detail reconstruction), dual-core Muse Native Video Model and Anime Production Engine architecture, Unified Generation Interface, temporal/character consistency, or the 10-scene Anime Benchmark.
---

# mvfm-2-anime-studio

## Summary

Guide the upgrade from existing video generation workflows to MVFM 2.0 for high-precision 2D Japanese anime film production. Keep native video generation and animation production controls connected through a versioned unified interface while prioritizing true visual quality over cosmetic filters or paid GPU training.

## When to Use

Use this skill when working on:

- Auditing existing Muse video model code, weights, inference entry points, and licenses before changing code (P0).
- Building the 10-scene Anime Benchmark and same-condition version comparisons (P1).
- Designing or implementing Anime Visual Fidelity Engine modules across line art, cel shading, background depth/integration, cinematic lighting, and detail reconstruction (P2).
- Optimizing Muse Native Video Model inference, conditioning, reproducibility, async progress, or mobile preview without paid training (P3).
- Building Character Identity Manager, Anime Motion Engine, Timeline Engine, Camera Controller, Scene Graph, or Temporal Consistency Engine (P4-P8).

## Steps

1. **Audit Before Refactoring (P0)**: Inspect real code, weights, and tests first. State clearly whether trainable weights exist and never label procedural code as a trained foundation model or claim unverified features/tests are complete.
2. **Establish Benchmark First (P1)**: Build a fixed 10-scene anime benchmark covering front close-up, profile/side face, two-character dialogue, walking, running, complex background, night scene, backlight, action scene, and multi-shot sequence. Save prompts, character/scene references, generation parameters, before/after outputs, and quality reports for apples-to-apples comparisons.
3. **Elevate Visual Fidelity (P2)**: Develop line art stabilization and contour detail without halos, broken lines, or sudden stroke-width jumps; cel shading layers and highlights without plastic over-smoothing; layered foreground/midground/background composition with character integration; ambient, key, fill, rim, and backlight consistency; and conservative detail restoration distinct from sharpening artifacts.
4. **Optimize Native Model Without Paid Training (P3)**: Improve inference flow, conditioning inputs, parameter reproducibility, async job progress, and Android preview ergonomics without assuming paid GPU training.
5. **Connect Dual Cores via Unified Interface (P4-P9)**: Link Muse Native Video Model and Anime Production Engine (character identity, motion, timeline, camera, scene graph, temporal consistency) through a versioned interface recording model/renderer versions, parameters, seeds, reference versions, resolution, fps, timing, and quality results, with rollback support and honest maturity tags (`completed`, `implemented-unverified`, `prototype`, `not-implemented`, `needs-training-resources`, `needs-extra-hardware`).

## Gotchas

- Never pass simple filters, sharpening, or raw upscaling off as native generation quality gains.
- Never hardcode vendor-specific fields into core orchestration or silently drop user edits and rollback state.
- Never fabricate benchmark scores or treat unverified prototypes as finished production modules.
