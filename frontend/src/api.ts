export type Health = { ok: boolean };

export type LanguageOption = { code: string; name: string };
export type TranslatePair = {
  from_code: string;
  from_name: string;
  to_code: string;
  to_name: string;
};

export type JobStatus = "queued" | "running" | "succeeded" | "failed";
export type JobStep =
  | "upload"
  | "extract_audio"
  | "stt"
  | "translate"
  | "write_srt"
  | "done";

export type JobParams = {
  language_mode: "auto" | "manual";
  language_code?: string | null;
  translate: boolean;
  target_language_code?: string | null;
  model_size: "tiny" | "base" | "small" | "medium" | "large-v3";
  device: "cpu" | "cuda";
  compute_type: "int8" | "int8_float16" | "float16" | "float32";
  offset_ms: number;
};

export type Job = {
  id: string;
  status: JobStatus;
  progress: number;
  step: JobStep;
  created_at: string;
  updated_at: string;
  input_filename?: string | null;
  input_path?: string | null;
  normalized_audio_path?: string | null;
  output_srt_path?: string | null;
  params: JobParams;
  error_message?: string | null;
};

export type WsJobMessage = {
  job_id: string;
  status: JobStatus;
  step: JobStep;
  progress: number;
  message: string;
  log?: string | null;
};

export type CreateJobRequest = {
  file: File;
  language_mode: "auto" | "manual";
  language_code?: string;
  translate: boolean;
  target_language_code?: string;
  model_size: JobParams["model_size"];
  device: JobParams["device"];
  compute_type: JobParams["compute_type"];
};

async function fetchJson<T>(input: RequestInfo, init?: RequestInit): Promise<T> {
  const res = await fetch(input, init);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status}: ${text || res.statusText}`);
  }
  return (await res.json()) as T;
}

export async function getHealth(): Promise<Health> {
  return fetchJson<Health>("/api/health");
}

export async function listLanguages(): Promise<LanguageOption[]> {
  const data = await fetchJson<{ languages: LanguageOption[] }>("/api/languages");
  return data.languages || [];
}

export async function listTranslatePairs(): Promise<{ pairs: TranslatePair[]; message?: string }> {
  return fetchJson<{ pairs: TranslatePair[]; message?: string }>("/api/translate/languages");
}

export async function createJob(req: CreateJobRequest): Promise<{ job_id: string }> {
  const form = new FormData();
  form.append("file", req.file);
  form.append("language_mode", req.language_mode);
  if (req.language_mode === "manual" && req.language_code) {
    form.append("language_code", req.language_code);
  }
  form.append("translate", req.translate ? "true" : "false");
  if (req.translate && req.target_language_code) {
    form.append("target_language_code", req.target_language_code);
  }
  form.append("model_size", req.model_size);
  form.append("device", req.device);
  form.append("compute_type", req.compute_type);

  return fetchJson<{ job_id: string }>("/api/jobs", {
    method: "POST",
    body: form,
  });
}

export async function getJob(jobId: string): Promise<Job> {
  return fetchJson<Job>(`/api/jobs/${jobId}`);
}

export function getDownloadUrl(jobId: string): string {
  return `/api/jobs/${jobId}/download`;
}

