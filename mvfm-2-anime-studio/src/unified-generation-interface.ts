export type ModuleMaturityStatus =
  | "COMPLETED"
  | "IMPLEMENTED_UNVERIFIED"
  | "PROTOTYPE"
  | "NOT_IMPLEMENTED"
  | "NEEDS_TRAINING_RESOURCES"
  | "NEEDS_EXTRA_HARDWARE";

export interface CharacterIdentityProfile {
  characterId: string;
  referenceImages: string[];
  faceStructure: string;
  hairDesign: string;
  clothing: string;
  bodyProportion: string;
  colorPalette: string[];
  visualStyle: string;
  expressionProfile: string[];
}

export interface SceneGraphState {
  sceneId: string;
  characterPositions: Record<string, string>;
  characterActions: Record<string, string>;
  cameraState: string;
  lightingState: string;
  environmentState: string;
  propState: Record<string, string>;
  timelinePositionSec: number;
}

export interface UnifiedGenerationRequest {
  interfaceVersion: "mvfm-2.0-proto.1";
  projectId: string;
  sceneId: string;
  characterProfiles: CharacterIdentityProfile[];
  styleReferenceId?: string;
  motionParams: Record<string, unknown>;
  cameraParams: Record<string, unknown>;
  generationParams: {
    width: number;
    height: number;
    fps: number;
    durationSec: number;
    seed?: number;
  };
  fidelityEnhancementParams: {
    lineArtStabilize: boolean;
    celShadingPreserve: boolean;
    lightingHarmonize: boolean;
    detailReconstructionMode: "NONE" | "CONSERVATIVE_RESTORE";
  };
  sceneState: SceneGraphState;
}

export interface GenerationAuditRecord {
  runId: string;
  modelVersion: string;
  rendererVersion: string;
  parametersSnapshot: Record<string, unknown>;
  seed?: number;
  characterRefVersions: Record<string, string>;
  sceneRefVersion: string;
  outputResolution: string;
  outputFps: number;
  elapsedMs: number;
  qualityReportSummary: Record<string, unknown>;
  status: ModuleMaturityStatus;
}
