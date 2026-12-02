export interface KPIBlock {
  total_jobs: number;
  remote_jobs: number;
  remote_share_pct: number;
  avg_min_experience: number | null;
  top_field: string | null;
}

export interface FieldStat {
  field: string;
  count: number;
  pct: number;
}

export interface ExperienceStat {
  tier: string;
  count: number;
  pct: number;
}

export interface SkillStat {
  skill: string;
  count: number;
  pct: number;
}

export interface MissingSkillStat {
  skill: string;
  missing_count: number;
}

export interface MatchSummary {
  total_matches: number;
  avg_score: number | null;
  high_match_rate_pct: number;
}

export interface MarketInsightsData {
  kpis: KPIBlock;
  available_fields: string[];
  by_field: FieldStat[];
  by_experience: ExperienceStat[];
  top_skills: SkillStat[];
  match_summary: MatchSummary | null;
  top_missing_skills: MissingSkillStat[];
  personal: PersonalInsights | null;
}

export interface MarketInsightsApiResponse {
  success: boolean;
  status_code: number;
  message: string;
  data: MarketInsightsData;
}

export interface MarketInsightsParams {
  field?: string;
  remoteOnly?: boolean;
}

export interface PersonalSkillGap {
  skill: string;
  demand_count: number;
  demand_pct: number;
  missing_in_matches: number;
}

export interface PersonalInsights {
  cv_filename: string | null;
  user_experience_years: number | null;
  market_avg_experience: number | null;
  experience_delta_years: number | null;
  total_personal_matches: number;
  personal_avg_score: number | null;
  personal_high_match_rate_pct: number;
  user_skills_count: number;
  top_personal_missing_skills: PersonalSkillGap[];
  strongest_matching_fields: FieldStat[];
}
