export type TaskState =
  | "DRAFT"
  | "PLANNED"
  | "QUEUED"
  | "RUNNING"
  | "REVIEW"
  | "APPROVED"
  | "COMPLETED"
  | "FAILED"
  | "CANCELLED";

export interface GenerationProvenance {
  resultId: string;
  taskId: string;
  shotId: string;
  modelId: string;
  provider: string;
  idempotencyKey: string;
  parametersHash: string;
  referenceAssetIds: string[];
  costUsd: number;
  createdAt: string;
}

export interface TaskRecord {
  taskId: string;
  projectId: string;
  shotId?: string;
  taskType: string;
  dependsOn: string[];
  idempotencyKey: string;
  state: TaskState;
  paused: boolean;
  retryCount: number;
  maxRetries: number;
  failureReason?: string;
  resultIds: string[];
  updatedAt: string;
}

const ALLOWED_TRANSITIONS: Record<TaskState, TaskState[]> = {
  DRAFT: ["PLANNED", "CANCELLED"],
  PLANNED: ["QUEUED", "CANCELLED"],
  QUEUED: ["RUNNING", "FAILED", "CANCELLED"],
  RUNNING: ["REVIEW", "COMPLETED", "FAILED", "CANCELLED"],
  REVIEW: ["APPROVED", "QUEUED", "FAILED", "CANCELLED"],
  APPROVED: ["COMPLETED", "CANCELLED"],
  COMPLETED: [],
  FAILED: ["QUEUED", "CANCELLED"],
  CANCELLED: ["PLANNED"],
};

export class ProductionCore {
  private tasks = new Map<string, TaskRecord>();
  private idempotencyIndex = new Map<string, string>();
  private provenanceStore = new Map<string, GenerationProvenance>();

  createOrGetTask(input: Omit<TaskRecord, "state" | "paused" | "retryCount" | "resultIds" | "updatedAt">): TaskRecord {
    const existingId = this.idempotencyIndex.get(input.idempotencyKey);
    if (existingId) {
      const existing = this.tasks.get(existingId);
      if (existing) return existing;
    }

    const record: TaskRecord = {
      ...input,
      state: "DRAFT",
      paused: false,
      retryCount: 0,
      resultIds: [],
      updatedAt: new Date().toISOString(),
    };
    this.tasks.set(record.taskId, record);
    this.idempotencyIndex.set(record.idempotencyKey, record.taskId);
    return record;
  }

  canStartTask(taskId: string): { ok: boolean; reason?: string } {
    const task = this.tasks.get(taskId);
    if (!task) return { ok: false, reason: "TASK_NOT_FOUND" };
    if (task.paused) return { ok: false, reason: "TASK_PAUSED" };
    if (task.state === "CANCELLED") return { ok: false, reason: "TASK_CANCELLED" };

    for (const depId of task.dependsOn) {
      const dep = this.tasks.get(depId);
      if (!dep || (dep.state !== "COMPLETED" && dep.state !== "APPROVED")) {
        return { ok: false, reason: `DEPENDENCY_NOT_READY:${depId}` };
      }
    }
    return { ok: true };
  }

  transition(taskId: string, nextState: TaskState, failureReason?: string): TaskRecord {
    const task = this.tasks.get(taskId);
    if (!task) throw new Error(`Task not found: ${taskId}`);
    if (!ALLOWED_TRANSITIONS[task.state].includes(nextState)) {
      throw new Error(`Invalid transition ${task.state} -> ${nextState} for task ${taskId}`);
    }
    task.state = nextState;
    if (nextState === "FAILED") {
      task.failureReason = failureReason ?? "UNKNOWN_FAILURE";
    } else if (nextState === "QUEUED" || nextState === "RUNNING") {
      task.failureReason = undefined;
    }
    task.updatedAt = new Date().toISOString();
    return task;
  }

  pause(taskId: string): TaskRecord {
    const task = this.tasks.get(taskId);
    if (!task) throw new Error(`Task not found: ${taskId}`);
    task.paused = true;
    task.updatedAt = new Date().toISOString();
    return task;
  }

  resume(taskId: string): TaskRecord {
    const task = this.tasks.get(taskId);
    if (!task) throw new Error(`Task not found: ${taskId}`);
    task.paused = false;
    task.updatedAt = new Date().toISOString();
    return task;
  }

  retry(taskId: string): TaskRecord {
    const task = this.tasks.get(taskId);
    if (!task) throw new Error(`Task not found: ${taskId}`);
    if (task.retryCount >= task.maxRetries) {
      throw new Error(`Max retries (${task.maxRetries}) reached for task ${taskId}`);
    }
    task.retryCount += 1;
    return this.transition(taskId, "QUEUED");
  }

  cancel(taskId: string): TaskRecord {
    return this.transition(taskId, "CANCELLED");
  }

  attachResult(provenance: GenerationProvenance): TaskRecord {
    const task = this.tasks.get(provenance.taskId);
    if (!task) throw new Error(`Task not found: ${provenance.taskId}`);
    this.provenanceStore.set(provenance.resultId, provenance);
    if (!task.resultIds.includes(provenance.resultId)) {
      task.resultIds.push(provenance.resultId);
    }
    task.updatedAt = new Date().toISOString();
    return task;
  }
}
