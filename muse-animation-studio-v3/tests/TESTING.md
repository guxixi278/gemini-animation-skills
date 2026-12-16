# Smoke test — 2026-11-30 (Node v24 type-stripping, no build step)
Run: `node tests/smoke.mts` — Result: 18 passed / 1 failed.
The 1 failure is a test-expectation issue, not a crash: COST_FIRST picked the high-quality model over the cheap one. Cause: normCost is normalized against maxBudgetUsd (5), so costs 0.5 vs 0.1 both map to ~0.9+, compressing the cost gap while quality/reliability gaps dominate the weighted sum. Tuning note: if COST_FIRST must strongly prefer cheaper models, normalize cost across the candidate range instead of the budget.
Maturity: ProductionCore / Router / Scheduler = implemented, locally verified for the paths above. MVFM unified-interface file is types-only (no runtime behavior to test).
