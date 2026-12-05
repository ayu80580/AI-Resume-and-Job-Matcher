/** Type definitions for the frontend. */

export interface MatchRequest {
  resume_text?: string;
  job_description_text?: string;
}

export interface MatchResponse {
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  resume_skills: string[];
  job_skills: string[];
  details: Record<string, unknown>;
}

export interface MatchResult {
  id: number;
  resume_filename: string;
  job_description_filename: string | null;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  resume_skills: string[];
  job_skills: string[];
  details: Record<string, unknown>;
  created_at: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  model_loaded: boolean;
}

export interface SkillCategory {
  name: string;
  skills: string[];
  color: string;
}