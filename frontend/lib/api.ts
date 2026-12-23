export interface Source {
  source_id: string;
  chunk_id: string;
  document_id: string;
  chunk_index: number;
  page_number: number | null;
}

export interface DocumentRecord {
  id: string;
  title: string;
  source: string;
  file_type: string;
  created_at: string;
  chunk_count: number;
  size_bytes: number;
}

export interface DashboardData {
  total_documents: number;
  total_chunks: number;
  recent_documents: DocumentRecord[];
}

export interface EvaluationData {
  top_k: number;
  repetitions: number;
  dataset_size: number;
  dataset_version: string;
  judgment_count: number;
  duration_seconds: number;
  results: Record<string, {
    precision_at_k: number;
    recall_at_k: number;
    mrr: number;
    hit_rate_at_k: number;
    precision_at_k_std: number;
    recall_at_k_std: number;
    mrr_std: number;
    hit_rate_at_k_std: number;
    duration_seconds: number;
    duration_std_seconds: number;
    latency_mean_seconds: number;
    latency_std_seconds: number;
    queries_evaluated: number;
    per_query: EvaluationQueryResult[];
    failed_queries: EvaluationQueryResult[];
  }>;
}

export interface EvaluationQueryResult {
  query: string;
  expected: string[];
  retrieved: string[];
  precision: number;
  recall: number;
  rr: number;
  hit_rate: number;
  latency_seconds: number;
  failed: boolean;
  error: string | null;
  results: Array<{ chunk_id: string; text: string }>;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init);
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : `Request failed (${response.status})`);
  }
  return body as T;
}

export interface QueryRequest {
  question: string;
  top_k?: number;
  max_context_tokens?: number;
  document_id?: string;
}

export interface QueryResponse {
  question: string;
  answer: string;
  sources: Source[];
  retrieved_count: number;
  included_count: number;
  context_tokens: number;
}

export async function checkBackendHealth() {
  return request<{
    status: string;
    service: string;
  }>("/api/health", { cache: "no-store" });
}

export async function askQuestion(
  data: QueryRequest
): Promise<QueryResponse> {
  return request<QueryResponse>("/api/backend/query", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });
}

export function getDashboard() {
  return request<DashboardData>("/api/backend/dashboard", { cache: "no-store" });
}

export function getDocuments() {
  return request<DocumentRecord[]>("/api/backend/documents", { cache: "no-store" });
}

export function uploadDocument(file: File, onProgress: (progress: number) => void) {
  return new Promise<DocumentRecord>((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", "/api/backend/documents");
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100));
    };
    request.onload = () => {
      let body: { detail?: string } | DocumentRecord | null = null;
      try {
        body = JSON.parse(request.responseText || "null") as { detail?: string } | DocumentRecord | null;
      } catch {
        reject(new Error(`Upload failed (${request.status}): the server returned an unreadable response.`));
        return;
      }
      if (request.status >= 200 && request.status < 300 && body && "id" in body) resolve(body);
      else reject(new Error(body && "detail" in body ? body.detail : `Upload failed (${request.status})`));
    };
    request.onerror = () => reject(new Error("Upload connection failed."));
    const form = new FormData();
    form.append("file", file);
    request.send(form);
  });
}

export function deleteDocument(id: string) {
  return request<void>(`/api/backend/documents/${encodeURIComponent(id)}`, { method: "DELETE" });
}

export function runEvaluation(topK = 3, repetitions = 1) {
  return request<EvaluationData>(`/api/backend/evaluation?top_k=${topK}&repetitions=${repetitions}`, { method: "POST" });
}
