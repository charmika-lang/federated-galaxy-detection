
export interface HealthResponse {
  status: string;
  service: string;
  torch_available: boolean;
  huggingface_available: boolean;
  device: string;
  phase: string;
}

export type AuditStatus =
  | "not_run"
  | "running"
  | "complete"
  | "blocked"
  | "failed";

export type AccessStatus =
  | "not_checked"
  | "public"
  | "gated"
  | "unavailable"
  | "unknown";

export interface DatasetRecord {
  dataset_id: string;
  name: string;
  survey: string;
  role: string;
  client_number: number | null;
  approximate_viewer_size: string;
  license: string;
  source_url: string;
  audit_status: AuditStatus;
  access_status: AccessStatus;
  usable_samples: number | null;
  image_columns: string[];
  label_columns: string[];
  schema_summary: Record<string, string>;
  error: string | null;
  last_audited_at: string | null;
}

export interface AuditJobResponse {
  job_id: string;
  status: "idle" | "running" | "complete" | "failed";
  completed: number;
  total: number;
  message: string;
  started_at: string | null;
  finished_at: string | null;
}

export interface DatasetStatusResponse {
  datasets: DatasetRecord[];
  audit_job: AuditJobResponse | null;
  total: number;
}

export interface TrainingStatus {
  status: "idle" | "queued" | "running" | "completed" | "failed";
  job_id: string | null;
  dataset_id: string | null;
  current_epoch: number;
  total_epochs: number;
  samples_seen: number;
  total_samples: number;
  loss: number | null;
  validation_accuracy: number | null;
  device: string | null;
  message: string;
  started_at: string | null;
  finished_at: string | null;
}

export interface ModelStatus {
  available: boolean;
  model_name: string;
  architecture: string;
  feature_dimension: number;
  trained_on: string | null;
  checkpoint_path: string | null;
  trained_at: string | null;
  message: string;
}

export interface FederatedClient {
  client_id: string;
  dataset_id: string;
  dataset_name: string;
  survey: string;
  client_number: number;
  status: "standby" | "training" | "complete" | "blocked";
  current_round: number;
  local_loss: number | null;
  validation_accuracy: number | null;
  samples: number | null;
  message: string;
}

export interface FederatedHistoryPoint {
  round: number;
  global_loss: number | null;
  global_accuracy: number | null;
  participating_clients: number;
  communication_mb: number | null;
}

export interface EvaluationResponse {
  status: "not_evaluated" | "running" | "complete" | "failed";
  message: string;
  metrics: Record<string, unknown>;
  generated_at: string | null;
}

export interface AnomalyCandidate {
  id: string;
  source: string;
  anomaly_score: number;
  predicted_morphology: string;
  uncertainty_entropy: number;
  quality_status: string;
  review_status: "unreviewed" | "review" | "dismissed";
  image_url: string | null;
}

export interface AnalysisResponse {
  status: "unavailable" | "completed";
  message: string;
  result: Record<string, unknown> | null;
}

const DATASET_ENTRIES: Array<
  [string, string, string, string, number | null, string]
> = [
  [
    "mwalmsley/gz2",
    "Galaxy Zoo 2",
    "SDSS",
    "Federated training client 1",
    1,
    "193,000+ images"
  ],
  [
    "mwalmsley/gz_desi",
    "Galaxy Zoo DESI",
    "DESI Legacy Imaging",
    "Federated training client 2",
    2,
    "403,000+ images"
  ],
  [
    "mwalmsley/gz_hubble",
    "Galaxy Zoo Hubble",
    "Hubble",
    "Federated training client 3",
    3,
    "97,400+ images"
  ],
  [
    "mwalmsley/gz_candels",
    "Galaxy Zoo CANDELS",
    "CANDELS / Hubble",
    "Federated training client 4",
    4,
    "48,600+ images"
  ],
  [
    "mwalmsley/gz_euclid",
    "Galaxy Zoo Euclid",
    "Euclid",
    "Held-out unseen survey",
    null,
    "172,000+ images"
  ],
  [
    "mwalmsley/euclid_strong_lens_expert_judges",
    "Euclid Strong Lens Expert Judges",
    "Euclid",
    "External anomaly benchmark",
    null,
    "Repository-defined"
  ],
  [
    "mwalmsley/jwst-ceers-mergers",
    "JWST CEERS Mergers",
    "JWST CEERS",
    "External anomaly benchmark",
    null,
    "Repository-defined"
  ]
];

export const DATASET_CATALOGUE: DatasetRecord[] =
  DATASET_ENTRIES.map(
    ([
      dataset_id,
      name,
      survey,
      role,
      client_number,
      approximate_viewer_size
    ]) => ({
      dataset_id,
      name,
      survey,
      role,
      client_number,
      approximate_viewer_size,
      license: "CC BY-NC-SA 4.0 / verify repository card",
      source_url: `https://huggingface.co/datasets/${dataset_id}`,
      audit_status: "not_run",
      access_status: "not_checked",
      usable_samples: null,
      image_columns: [],
      label_columns: [],
      schema_summary: {},
      error: null,
      last_audited_at: null
    })
  );
