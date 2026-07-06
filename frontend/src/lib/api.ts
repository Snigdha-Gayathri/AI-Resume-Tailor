import type {
  JobStatus,
  SettingsResponse,
  SettingsUpdate,
} from "./types";

const API_BASE = import.meta.env.VITE_API_URL || "/api";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...(options?.body instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
      ...options?.headers,
    },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      detail = data?.detail || detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const api = {
  health: () => request<{ status: string; provider: string }>("/health"),

  getSettings: () => request<SettingsResponse>("/settings"),

  putSettings: (payload: SettingsUpdate) =>
    request<SettingsResponse>("/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  /** Upload resume + optional JD; returns a job id to poll. */
  processResume: async (params: {
    resume: File;
    jd?: File | null;
    jobTitleHint?: string;
    companyHint?: string;
  }): Promise<{ job_id: string }> => {
    const form = new FormData();
    form.append("resume", params.resume, params.resume.name);
    if (params.jd) form.append("jd", params.jd, params.jd.name);
    if (params.jobTitleHint)
      form.append("job_title_hint", params.jobTitleHint);
    if (params.companyHint) form.append("company_hint", params.companyHint);
    return request<{ job_id: string }>("/process", {
      method: "POST",
      body: form,
    });
  },

  getJob: (jobId: string) => request<JobStatus>(`/jobs/${jobId}`),

  /** Direct download URL for a generated artifact. */
  downloadUrl: (jobId: string, kind: "pdf" | "docx" | "ats") =>
    `${API_BASE}/download/${jobId}/${kind}`,

  /** Image preview URL for an original/tailored page. */
  previewUrl: (jobId: string, side: "original" | "tailored", page: number) =>
    `${API_BASE}/preview/${jobId}/${side}/${page}`,
};
