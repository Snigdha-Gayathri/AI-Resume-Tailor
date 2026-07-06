// Types mirror the FastAPI backend schemas (see backend/app/schemas.py).

export type ProcessingStage =
  | "queued"
  | "reading_resume"
  | "reading_jd"
  | "analyzing_ats"
  | "researching_company"
  | "optimizing_resume"
  | "generating_pdf"
  | "completed"
  | "failed";

export interface PreviewLine {
  original: string;
  tailored: string;
  changed: boolean;
}

export interface KeywordItem {
  keyword: string;
  coverage: number;
  present_in_resume: boolean;
  present_in_jd: boolean;
}

export interface SectionStrength {
  section: string;
  score: number;
}

export interface ATSSuggestion {
  section?: string | null;
  suggestion: string;
}

export interface ATSReport {
  ats_score: number;
  keyword_match_pct: number;
  missing_keywords: string[];
  matched_keywords: string[];
  strengths: string[];
  weaknesses: string[];
  suggestions: ATSSuggestion[];
  section_strengths: SectionStrength[];
  keyword_cloud: KeywordItem[];
  improvement_summary: string;
  generated_by_ai?: boolean;
}

export interface JobStatus {
  job_id: string;
  status: ProcessingStage;
  progress: number;
  stage_message: string;
  error?: string | null;
  preview: PreviewLine[];
  ats_report: ATSReport | null;
  original_pages: number;
  tailored_pages: number;
  downloads: Record<string, string>;
  input_format: string | null;
}

export interface SettingsResponse {
  provider: string;
  model: string;
  company_research_enabled: boolean;
  presets: Record<string, string>;
}

export interface SettingsUpdate {
  provider?: string;
  model?: string;
  api_key?: string;
  company_research_enabled?: boolean;
}
