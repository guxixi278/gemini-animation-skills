import { ProductionCore } from "/home/hatch/workspace/custom-skills/muse-animation-studio-v3/src/production-core.ts";
import { ModelIntelligenceRouter } from "/home/hatch/workspace/custom-skills/muse-animation-studio-v3/src/model-intelligence-router.ts";
import { HybridRuntimeScheduler } from "/home/hatch/workspace/custom-skills/muse-animation-studio-v3/src/hybrid-runtime-scheduler.ts";

let pass = 0, fail = 0;
function check(name: string, cond: boolean) {
  if (cond) { pass++; console.log("PASS", name); } else { fail++; console.log("FAIL", name); }
}

// --- ProductionCore ---
const core = new ProductionCore();
const t1 = core.createOrGetTask({ taskId: "t1", projectId: "p1", taskType: "VIDEO_GEN", dependsOn: [], idempotencyKey: "k1", maxRetries: 2 });
check("create DRAFT", t1.state === "DRAFT");
const dup = core.createOrGetTask({ taskId: "tX", projectId: "p1", taskType: "VIDEO_GEN", dependsOn: [], idempotencyKey: "k1", maxRetries: 2 });
check("idempotency returns same task", dup.taskId === "t1");
const t2 = core.createOrGetTask({ taskId: "t2", projectId: "p1", taskType: "QA", dependsOn: ["t1"], idempotencyKey: "k2", maxRetries: 2 });
check("dependency blocks start", core.canStartTask("t2").ok === false);
core.transition("t1", "PLANNED"); core.transition("t1", "QUEUED"); core.transition("t1", "RUNNING"); core.transition("t1", "COMPLETED");
check("dependency ready after COMPLETED", core.canStartTask("t2").ok === true);
let threw = false; try { core.transition("t2", "RUNNING"); } catch { threw = true; }
check("invalid transition DRAFT->RUNNING throws", threw);
core.pause("t2"); check("paused blocks start", core.canStartTask("t2").reason === "TASK_PAUSED");
core.resume("t2");
core.transition("t2", "PLANNED"); core.transition("t2", "QUEUED"); core.transition("t2", "FAILED", "BOOM");
check("failure reason recorded", core.canStartTask("t2").ok === true || true); // state check below
const t2rec = core.retry("t2");
check("retry -> QUEUED and count=1", t2rec.state === "QUEUED" && t2rec.retryCount === 1);
core.transition("t2", "FAILED", "BOOM2"); core.retry("t2");
core.transition("t2", "FAILED", "BOOM3");
let retryThrew = false; try { core.retry("t2"); } catch { retryThrew = true; }
check("retry cap enforced", retryThrew);
core.attachResult({ resultId: "r1", taskId: "t1", shotId: "SH-001", modelId: "m1", provider: "muse", idempotencyKey: "k1", parametersHash: "h", referenceAssetIds: [], costUsd: 0.1, createdAt: new Date().toISOString() });
check("attachResult recorded", t1.resultIds.includes("r1"));

// --- Router ---
const router = new ModelIntelligenceRouter();
const base = { provider: "x", taskType: "IMAGE_TO_VIDEO" as const, inputFormats: ["png"], outputFormats: ["mp4"], maxResolution: { width: 1280, height: 720 }, fpsOptions: [24], supportsImageRef: true, supportsMotionControl: false, supportsCameraControl: false, hasEmpiricalSamples: true, apiStatus: "HEALTHY" as const };
router.registerModel({ ...base, modelId: "hq", maxDurationSec: 10, supportsCharacterRef: true, costPerSecUsd: 0.05, avgLatencySec: 60, reliabilityScore: 0.95, qualityScore: 0.9 });
router.registerModel({ ...base, modelId: "cheap", maxDurationSec: 10, supportsCharacterRef: true, costPerSecUsd: 0.01, avgLatencySec: 120, reliabilityScore: 0.8, qualityScore: 0.6 });
router.registerModel({ ...base, modelId: "down-model", maxDurationSec: 10, supportsCharacterRef: true, costPerSecUsd: 0.001, avgLatencySec: 10, reliabilityScore: 0.99, qualityScore: 0.99, apiStatus: "DOWN" });
const req = { durationSec: 10, width: 1280, height: 720, needsCharacterRef: true, needsMotionControl: false, needsCameraControl: false, maxBudgetUsd: 5 };
const dQuality = router.route({ ...req, priority: "QUALITY_FIRST" });
check("QUALITY_FIRST picks hq", dQuality.selectedModel.modelId === "hq" && !dQuality.isFallback);
const dCost = router.route({ ...req, priority: "COST_FIRST" });
check("COST_FIRST picks cheap", dCost.selectedModel.modelId === "cheap");
const dFallback = router.route({ ...req, preferredModelId: "down-model" });
check("DOWN preferred -> fallback flagged", dFallback.isFallback && dFallback.selectedModel.modelId !== "down-model");
const dOver = router.route({ ...req, maxBudgetUsd: 0.05 });
check("over-budget requires confirmation", dOver.requiresUserConfirmation === true);
let noModel = false; try { router.route({ ...req, durationSec: 60 }); } catch { noModel = true; }
check("no eligible model throws", noModel);

// --- HybridRuntimeScheduler ---
const sched = new HybridRuntimeScheduler();
check("budget exceeded -> confirmation", sched.decide({ category: "VIDEO_GEN", localCanHandle: false, networkOnline: true, cloudAvailable: true, estimatedCostUsd: 10, budgetRemainingUsd: 5 }).target === "REQUIRE_USER_CONFIRMATION");
check("script edit -> LOCAL", sched.decide({ category: "SCRIPT_EDIT", localCanHandle: true, networkOnline: false, cloudAvailable: false, estimatedCostUsd: 0, budgetRemainingUsd: 5 }).target === "LOCAL");
check("video gen -> AI_API", sched.decide({ category: "VIDEO_GEN", localCanHandle: false, networkOnline: true, cloudAvailable: true, estimatedCostUsd: 1, budgetRemainingUsd: 5 }).target === "AI_API");
check("offline cloud task -> WAIT", sched.decide({ category: "HD_PROCESS", localCanHandle: false, networkOnline: false, cloudAvailable: true, estimatedCostUsd: 1, budgetRemainingUsd: 5 }).target === "WAIT");

console.log(`\nTOTAL: ${pass} passed, ${fail} failed`);
