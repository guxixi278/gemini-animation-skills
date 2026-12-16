---
name: muse-animation-studio
description: Architect, upgrade, and operate Muse 3.0 as an AI-Native Hybrid Animation Studio built on top of existing video generation models. Use when the user asks about Muse 3.0 architecture, upgrading from Muse 2.0, Production Core state machines, Model Intelligence Router, Hybrid Runtime Manager, AI Director shot specs, Continuity Manager, Quality Feedback Loop, Cost Manager, or Tidal Fragments test scenarios.
---

# muse-animation-studio

## Summary

Guide the design, upgrade from Muse 2.0, and operation of Muse 3.0 as an AI-Native Hybrid Animation Studio. Focus engineering effort on orchestration, shot/motion/character control, model routing, hybrid local-cloud execution, continuity, quality recovery, and budget enforcement rather than building a 2D/3D engine from scratch.

## When to Use

Use this skill when working on:

- Upgrading Muse 2.0 to Muse 3.0 or auditing existing codebase readiness before refactoring.
- Designing or implementing Production Core tasks, state machines, dependencies, versions, or provenance.
- Building Model Intelligence Router capabilities, priority modes, fallback/degradation rules, or empirical model history.
- Scheduling local vs. cloud tasks, idempotency keys, breakpoint/resume recovery, or network interruption handling in Hybrid Runtime Manager.
- Generating or modifying structured ShotSpec plans in AI Director with user override retention.
- Tracking character/scene state and continuity checks in Continuity Manager.
- Running multi-source quality scoring and targeted shot repair in Quality Feedback Loop.
- Enforcing budgets, cost estimation, and hard stop/confirmation rules in Cost Manager.
- Planning or reviewing verification runs such as the Tidal Fragments demo scenarios.

## Steps

1. **Audit Before Coding (P0)**: Inspect the real codebase, tests, and assets first. Classify modules by actual state (usable, prototype, unimplemented) and output five deliverables: existing features, code reuse, architectural defects, upgrade plan, and dependency graph. Do not rewrite working systems just for uniformity, and never claim unverified modules or tests are complete.
2. **Enforce Core Positioning**: Keep underlying video models swappable behind unified interfaces without hardcoding vendor-specific fields into core logic. Prioritize shot control, motion constraints, character consistency, routing, and quality management over building a full 2D/3D engine or inflating module counts.
3. **Build Production Core (P1)**: Assign unique IDs to all tasks and trace every output back to its shot, model, parameters, and reference assets. Implement task states `DRAFT`, `PLANNED`, `QUEUED`, `RUNNING`, `REVIEW`, `APPROVED`, `COMPLETED`, `FAILED`, and `CANCELLED`, supporting pause, resume, retry, cancel, dependency resolution, failure reasons, result tracking, and project version rollback.
4. **Route Models Intelligently (P2)**: Register model capabilities (provider, task type, input/output formats, max resolution, max duration, fps, image/character reference, motion/camera control, pricing, latency, reliability, API status). Support `QUALITY_FIRST`, `BALANCED` (default), `COST_FIRST`, and `SPEED_FIRST`. On primary failure, check backups against minimum quality and cost rules, ask for user confirmation when lowering quality or exceeding cost thresholds, log degradation reasons, and never fabricate quality rankings without real samples.
5. **Balance Hybrid Runtime (P3)**: Prefer local execution for script/storyboard editing, asset browsing, light image work, timeline editing, preview, task management, and cache management. Prefer cloud execution for video generation, multi-model parallel runs, HD processing, batch shots, heavy compositing, and heavy quality checks. Route across `LOCAL`, `CLOUD_WORKER`, `AI_API`, `WAIT`, and `REQUIRE_USER_CONFIRMATION` using device capability, network state, cloud availability, cost, and quality requirements, with idempotency keys, state persistence, resume, deduplication, cache, and upload/download recovery.
6. **Direct and Track Continuity (P4-P5)**: Have AI Director turn script, character/scene settings, relationships, emotion arcs, duration targets, visual style, and goals into structured `ShotSpec` items (scene, count, duration, shot size, camera angle, camera movement, character blocking, action, emotion, lighting, reference assets, model choice, post-processing) while preserving user edits and never altering confirmed plot points. Have Continuity Manager read and verify character (appearance, outfit, pose, expression, injuries/state, props, location, plot state) and scene (spatial layout, time, weather, lighting, key objects, character positions, scene changes) state before and after each shot, allowing manual overrides rather than guessing plot facts.
7. **Repair Quality and Guard Cost (P6-P7)**: Separate automated metrics, model-assisted judgments, and human evaluations in quality scoring. Diagnose and fix failing shots locally first (re-generating the shot, switching models, refining prompts, or updating references) within budget and retry caps instead of regenerating the whole project. Track per-shot, per-project, daily, and monthly budgets, spend across models/cloud/storage, failed-task spend, and rework spend; estimate costs upfront and pause for user confirmation before exceeding budget.
8. **Verify End-to-End Vertically (P8)**: Build a working vertical slice first, then validate with concrete scenarios (such as dialogue, dynamic action, multi-shot scenes, hybrid execution, and budget/outage/duplicate-submission handling) using real execution logs without faking outputs or test results. Keep API keys strictly server-side and check dependency licenses.

## Gotchas

- Never treat a prototype or unverified feature as production-ready or tested, especially under sandbox or missing-service constraints.
- Never silently lower resolution or quality during model fallback without explicit user confirmation when required.
- Never allow unbounded retries, duplicate billing without idempotency keys, or hidden costs from failed or reworked tasks.
- Never let AI Director or Continuity Manager silently overwrite user-confirmed story or state facts.
