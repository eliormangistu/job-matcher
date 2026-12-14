from typing import Optional

from pydantic import BaseModel


class KPIBlock(BaseModel):
    total_jobs: int
    remote_jobs: int
    remote_share_pct: float
    avg_min_experience: Optional[float]
    top_field: Optional[str]


class FieldStat(BaseModel):
    field: str
    count: int
    pct: float


class ExperienceStat(BaseModel):
    tier: str
    count: int
    pct: float


class SkillStat(BaseModel):
    skill: str
    count: int
    pct: float


class MissingSkillStat(BaseModel):
    skill: str
    missing_count: int


class MatchSummary(BaseModel):
    total_matches: int
    avg_score: Optional[float]
    high_match_rate_pct: float


class PersonalSkillGap(BaseModel):
    skill: str
    demand_count: int
    demand_pct: float
    missing_in_matches: int


class PersonalInsights(BaseModel):
    cv_filename: Optional[str] = None
    user_experience_years: Optional[float] = None
    market_avg_experience: Optional[float] = None
    experience_delta_years: Optional[float] = None
    total_personal_matches: int
    personal_avg_score: Optional[float] = None
    personal_high_match_rate_pct: float
    user_skills_count: int
    top_personal_missing_skills: list[PersonalSkillGap] = []
    strongest_matching_fields: list[FieldStat] = []


class MarketInsightsResponse(BaseModel):
    kpis: KPIBlock
    available_fields: list[str]
    by_field: list[FieldStat]
    by_experience: list[ExperienceStat]
    top_skills: list[SkillStat]
    match_summary: Optional[MatchSummary] = None
    top_missing_skills: list[MissingSkillStat] = []
    personal: Optional[PersonalInsights] = None
