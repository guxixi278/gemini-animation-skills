export type RoutingPriority = "QUALITY_FIRST" | "BALANCED" | "COST_FIRST" | "SPEED_FIRST";
export type ApiHealthStatus = "HEALTHY" | "DEGRADED" | "DOWN";

export interface ModelCapability {
  modelId: string;
  provider: string;
  taskType: "TEXT_TO_VIDEO" | "IMAGE_TO_VIDEO" | "MOTION_CONTROL";
  inputFormats: string[];
  outputFormats: string[];
  maxResolution: { width: number; height: number };
  maxDurationSec: number;
  fpsOptions: number[];
  supportsImageRef: boolean;
  supportsCharacterRef: boolean;
  supportsMotionControl: boolean;
  supportsCameraControl: boolean;
  costPerSecUsd: number;
  avgLatencySec: number;
  reliabilityScore: number; // 0..1
  qualityScore: number;     // 0..1 (仅在有真实样本评估后更新)
  hasEmpiricalSamples: boolean;
  apiStatus: ApiHealthStatus;
}

export interface RoutingRequest {
  preferredModelId?: string;
  priority?: RoutingPriority;
  durationSec: number;
  width: number;
  height: number;
  needsCharacterRef: boolean;
  needsMotionControl: boolean;
  needsCameraControl: boolean;
  maxBudgetUsd?: number;
}

export interface RoutingDecision {
  selectedModel: ModelCapability;
  isFallback: boolean;
  requiresUserConfirmation: boolean;
  reason: string;
  estimatedCostUsd: number;
}

export class ModelIntelligenceRouter {
  private registry = new Map<string, ModelCapability>();

  registerModel(cap: ModelCapability): void {
    this.registry.set(cap.modelId, cap);
  }

  private fitsConstraints(m: ModelCapability, req: RoutingRequest): boolean {
    if (m.apiStatus === "DOWN") return false;
    if (m.maxDurationSec < req.durationSec) return false;
    if (m.maxResolution.width < req.width || m.maxResolution.height < req.height) return false;
    if (req.needsCharacterRef && !m.supportsCharacterRef) return false;
    if (req.needsMotionControl && !m.supportsMotionControl) return false;
    if (req.needsCameraControl && !m.supportsCameraControl) return false;
    return true;
  }

  private scoreModel(m: ModelCapability, req: RoutingRequest, priority: RoutingPriority): number {
    const estimatedCost = m.costPerSecUsd * req.durationSec;
    const normCost = Math.max(0, 1 - estimatedCost / Math.max(req.maxBudgetUsd ?? 5, 0.01));
    const normSpeed = Math.max(0, 1 - m.avgLatencySec / 180);
    const qualityBasis = m.hasEmpiricalSamples ? m.qualityScore : 0.5;
    const rel = m.reliabilityScore;

    switch (priority) {
      case "QUALITY_FIRST":
        return qualityBasis * 0.55 + rel * 0.25 + normCost * 0.1 + normSpeed * 0.1;
      case "COST_FIRST":
        return normCost * 0.55 + rel * 0.2 + qualityBasis * 0.15 + normSpeed * 0.1;
      case "SPEED_FIRST":
        return normSpeed * 0.5 + rel * 0.25 + qualityBasis * 0.15 + normCost * 0.1;
      case "BALANCED":
      default:
        return qualityBasis * 0.3 + normCost * 0.25 + rel * 0.25 + normSpeed * 0.2;
    }
  }

  route(req: RoutingRequest): RoutingDecision {
    const priority = req.priority ?? "BALANCED";
    const candidates = Array.from(this.registry.values()).filter((m) => this.fitsConstraints(m, req));

    if (candidates.length === 0) {
      throw new Error("NO_ELIGIBLE_MODEL_AVAILABLE");
    }

    candidates.sort((a, b) => this.scoreModel(b, req, priority) - this.scoreModel(a, req, priority));
    const best = candidates[0];
    const estimatedCostUsd = Number((best.costPerSecUsd * req.durationSec).toFixed(4));

    if (req.preferredModelId) {
      const preferred = this.registry.get(req.preferredModelId);
      const preferredOk = preferred ? this.fitsConstraints(preferred, req) : false;
      if (!preferredOk) {
        const overBudget = req.maxBudgetUsd !== undefined && estimatedCostUsd > req.maxBudgetUsd;
        const statusNote = preferred ? `status=${preferred.apiStatus}` : "not_found";
        return {
          selectedModel: best,
          isFallback: true,
          requiresUserConfirmation: overBudget,
          reason: `FALLBACK_FROM:${req.preferredModelId}(${statusNote})->TO:${best.modelId}`,
          estimatedCostUsd,
        };
      }
    }

    const overBudget = req.maxBudgetUsd !== undefined && estimatedCostUsd > req.maxBudgetUsd;
    return {
      selectedModel: best,
      isFallback: false,
      requiresUserConfirmation: overBudget,
      reason: `SELECTED:${best.modelId}:PRIORITY=${priority}`,
      estimatedCostUsd,
    };
  }
}
