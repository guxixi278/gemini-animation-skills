export type HybridTaskCategory =
  | "SCRIPT_EDIT"
  | "STORYBOARD_EDIT"
  | "ASSET_BROWSE"
  | "LIGHT_IMAGE"
  | "TIMELINE_EDIT"
  | "PREVIEW"
  | "TASK_MGMT"
  | "CACHE_MGMT"
  | "VIDEO_GEN"
  | "MULTI_MODEL_GEN"
  | "HD_PROCESS"
  | "BATCH_SHOTS"
  | "HEAVY_COMPOSITE"
  | "HEAVY_QA";

export type ExecutionLocation =
  | "LOCAL"
  | "CLOUD_WORKER"
  | "AI_API"
  | "WAIT"
  | "REQUIRE_USER_CONFIRMATION";

export interface RuntimeContext {
  category: HybridTaskCategory;
  localCanHandle: boolean;
  networkOnline: boolean;
  cloudAvailable: boolean;
  estimatedCostUsd: number;
  budgetRemainingUsd: number;
}

export class HybridRuntimeScheduler {
  private static readonly LOCAL_PREFERRED = new Set<HybridTaskCategory>([
    "SCRIPT_EDIT",
    "STORYBOARD_EDIT",
    "ASSET_BROWSE",
    "LIGHT_IMAGE",
    "TIMELINE_EDIT",
    "PREVIEW",
    "TASK_MGMT",
    "CACHE_MGMT",
  ]);

  decide(ctx: RuntimeContext): { target: ExecutionLocation; reason: string } {
    if (ctx.estimatedCostUsd > ctx.budgetRemainingUsd) {
      return {
        target: "REQUIRE_USER_CONFIRMATION",
        reason: `BUDGET_EXCEEDED:est=${ctx.estimatedCostUsd},rem=${ctx.budgetRemainingUsd}`,
      };
    }

    if (HybridRuntimeScheduler.LOCAL_PREFERRED.has(ctx.category)) {
      if (ctx.localCanHandle) {
        return { target: "LOCAL", reason: "LOCAL_PREFERRED_AND_CAPABLE" };
      }
      if (ctx.cloudAvailable && ctx.networkOnline) {
        return { target: "CLOUD_WORKER", reason: "LOCAL_UNAVAILABLE_FALLBACK_CLOUD" };
      }
      return { target: "WAIT", reason: "NO_AVAILABLE_RUNTIME_FOR_LOCAL_TASK" };
    }

    if (!ctx.networkOnline) {
      return { target: "WAIT", reason: "NETWORK_OFFLINE_FOR_CLOUD_TASK" };
    }

    if (ctx.category === "VIDEO_GEN" || ctx.category === "MULTI_MODEL_GEN") {
      return { target: "AI_API", reason: "CLOUD_GENERATION_VIA_PROVIDER_ADAPTER" };
    }

    if (ctx.cloudAvailable) {
      return { target: "CLOUD_WORKER", reason: "CLOUD_HEAVY_WORKLOAD" };
    }

    return { target: "WAIT", reason: "CLOUD_UNAVAILABLE" };
  }
}
