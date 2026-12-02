import ast
import json
from collections import Counter
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import (
    ALLOWED_JOB_FIELDS,
    ANALYTICS_EXPERIENCE_TIERS,
    ANALYTICS_HIGH_MATCH_THRESHOLD_PERCENT,
    ANALYTICS_HIGH_MATCH_THRESHOLD_UNIT,
    ANALYTICS_TOP_FIELDS_LIMIT,
    ANALYTICS_TOP_MISSING_SKILLS_LIMIT,
    ANALYTICS_TOP_SKILLS_LIMIT,
    ANALYTICS_UNSPECIFIED_TIER,
)
from app.core.logger import ServiceLogger
from app.models.job import Job
from app.repositories.analytics import (
    get_available_fields_with_counts,
    get_filtered_jobs,
    get_filtered_match_rows,
    get_jobs_by_ids,
)
from app.repositories.cv import get_by_user_id
from app.repositories.cv_match import get_by_cv_id
from app.schemas.responses.analytics import (
    ExperienceStat,
    FieldStat,
    KPIBlock,
    MarketInsightsResponse,
    MatchSummary,
    MissingSkillStat,
    PersonalInsights,
    PersonalSkillGap,
    SkillStat,
)

logger = ServiceLogger("analytics")


def parse_skills(raw_val) -> list[str]:
    if not raw_val:
        return []
    if isinstance(raw_val, list):
        return [str(s).strip() for s in raw_val if str(s).strip()]
    if isinstance(raw_val, str):
        cleaned = raw_val.strip()
        if not cleaned or cleaned == "[]":
            return []
        for parser in (json.loads, ast.literal_eval):
            try:
                parsed = parser(cleaned)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except Exception:
                pass
        return [
            part.strip().strip("'\"") for part in cleaned.split(",") if part.strip()
        ]
    return []


def classify_experience_tier(years_val) -> str:
    if years_val is None:
        return ANALYTICS_UNSPECIFIED_TIER
    try:
        years = float(years_val)
    except (ValueError, TypeError):
        return ANALYTICS_UNSPECIFIED_TIER

    for label, min_yrs, max_yrs in ANALYTICS_EXPERIENCE_TIERS:
        above_min = (
            years > min_yrs
            if label != ANALYTICS_EXPERIENCE_TIERS[0][0]
            else years >= min_yrs
        )
        within_max = max_yrs is None or years <= max_yrs
        if above_min and within_max:
            return label

    return ANALYTICS_UNSPECIFIED_TIER


def _order_fields(fields: list[str]) -> list[str]:
    preferred = [f for f in ALLOWED_JOB_FIELDS if f in fields]
    remaining = [f for f in fields if f not in preferred]
    return preferred + remaining


def _fetch_available_fields(db: Session) -> list[str]:
    rows = get_available_fields_with_counts(db=db)
    return _order_fields([field_name for field_name, _ in rows])


def _calculate_score_stats(scores: list[float]) -> tuple[Optional[float], float]:
    if not scores:
        return None, 0.0

    threshold = (
        ANALYTICS_HIGH_MATCH_THRESHOLD_UNIT
        if max(scores) <= 1.0
        else ANALYTICS_HIGH_MATCH_THRESHOLD_PERCENT
    )
    high_matches = sum(1 for score in scores if score >= threshold)
    avg_score = round(sum(scores) / len(scores), 2)
    high_rate = round((high_matches / len(scores)) * 100, 1)
    return avg_score, high_rate


def _build_match_insights(
    db: Session,
    field: Optional[str],
    remote_only: bool,
) -> tuple[MatchSummary, list[MissingSkillStat]]:
    match_rows = get_filtered_match_rows(
        db=db,
        field=field,
        remote_only=remote_only,
    )

    scores: list[float] = []
    missing_counter: Counter[str] = Counter()

    for row in match_rows:
        if row.score is not None:
            scores.append(float(row.score))
        for skill in set(parse_skills(row.missing_skills)):
            missing_counter[skill] += 1

    avg_score, high_rate = _calculate_score_stats(scores)
    summary = MatchSummary(
        total_matches=len(match_rows),
        avg_score=avg_score,
        high_match_rate_pct=high_rate,
    )

    top_missing = [
        MissingSkillStat(skill=skill, missing_count=count)
        for skill, count in missing_counter.most_common(
            ANALYTICS_TOP_MISSING_SKILLS_LIMIT
        )
    ]
    return summary, top_missing


def _build_personal_insights(
    db: Session,
    user_id: Optional[int],
    field: Optional[str],
    remote_only: bool,
    job_rows: list,
    market_avg_experience: Optional[float],
) -> Optional[PersonalInsights]:
    if not user_id:
        return None

    cv = get_by_user_id(db=db, user_id=user_id)
    if not cv:
        return None

    user_exp = (
        float(cv.years_of_experience) if cv.years_of_experience is not None else None
    )
    exp_delta = (
        round(user_exp - market_avg_experience, 1)
        if user_exp is not None and market_avg_experience is not None
        else None
    )
    user_skills_count = len(set(parse_skills(cv.skills)))

    matches = get_by_cv_id(db=db, cv_id=cv.id)
    if not matches:
        return PersonalInsights(
            cv_filename=cv.filename,
            user_experience_years=user_exp,
            market_avg_experience=market_avg_experience,
            experience_delta_years=exp_delta,
            total_personal_matches=0,
            personal_avg_score=None,
            personal_high_match_rate_pct=0.0,
            user_skills_count=user_skills_count,
            top_personal_missing_skills=[],
            strongest_matching_fields=[],
        )

    job_by_id: dict[int, object] = {}
    for row in job_rows:
        job_obj = row[0] if isinstance(row, tuple) else row
        job_id = getattr(job_obj, "id", None)
        if job_id is not None:
            job_by_id[job_id] = job_obj

    missing_job_ids = list({m.job_id for m in matches if m.job_id not in job_by_id})
    for job in get_jobs_by_ids(db=db, job_ids=missing_job_ids):
        job_by_id[job.id] = job

    filtered_matches = []
    for match in matches:
        job = job_by_id.get(match.job_id)
        if not job:
            continue

        raw_field = getattr(job, "field_clean", None)
        if raw_field is None:
            raw_field = getattr(job, "field", "")
        job_field = (raw_field or "").strip() or ANALYTICS_UNSPECIFIED_TIER

        is_remote_val = getattr(job, "is_remote", None)
        if is_remote_val is None:
            is_remote_val = getattr(job, "remote", False)

        if field and field != "All" and job_field != field:
            continue
        if remote_only and not bool(is_remote_val):
            continue

        filtered_matches.append((match, job_field))

    scores = [float(m.score) for m, _ in filtered_matches if m.score is not None]
    personal_avg_score, personal_high_rate = _calculate_score_stats(scores)

    total_jobs = len(job_rows)
    market_skill_counts: Counter[str] = Counter()
    for row in job_rows:
        job_obj = row[0] if isinstance(row, tuple) else row
        req_skills = getattr(job_obj, "required_skills", None)
        for skill in set(parse_skills(req_skills)):
            market_skill_counts[skill] += 1

    personal_missing_counter: Counter[str] = Counter()
    for match, _ in filtered_matches:
        for skill in set(parse_skills(match.missing_skills)):
            personal_missing_counter[skill] += 1

    top_personal_gaps = [
        PersonalSkillGap(
            skill=skill,
            demand_count=market_skill_counts[skill],
            demand_pct=round((market_skill_counts[skill] / total_jobs) * 100, 1)
            if total_jobs > 0
            else 0.0,
            missing_in_matches=missing_count,
        )
        for skill, missing_count in personal_missing_counter.most_common(
            ANALYTICS_TOP_MISSING_SKILLS_LIMIT
        )
    ]

    total_pm = len(filtered_matches)
    field_counter: Counter[str] = Counter(
        job_field for _, job_field in filtered_matches
    )
    strongest_fields = [
        FieldStat(
            field=f_name,
            count=cnt,
            pct=round((cnt / total_pm) * 100, 1) if total_pm > 0 else 0.0,
        )
        for f_name, cnt in field_counter.most_common(5)
    ]

    return PersonalInsights(
        cv_filename=cv.filename,
        user_experience_years=user_exp,
        market_avg_experience=market_avg_experience,
        experience_delta_years=exp_delta,
        total_personal_matches=total_pm,
        personal_avg_score=personal_avg_score,
        personal_high_match_rate_pct=personal_high_rate,
        user_skills_count=user_skills_count,
        top_personal_missing_skills=top_personal_gaps,
        strongest_matching_fields=strongest_fields,
    )


def build_market_insights(
    db: Session,
    field: Optional[str] = None,
    remote_only: bool = False,
    user_id: Optional[int] = None,
) -> MarketInsightsResponse:
    logger.info(
        "Building market insights",
        action="build_market_insights",
        user_id=user_id,
    )

    available_fields = _fetch_available_fields(db)
    job_rows = get_filtered_jobs(db=db, field=field, remote_only=remote_only)
    match_summary, top_missing_skills = _build_match_insights(
        db=db,
        field=field,
        remote_only=remote_only,
    )

    total_jobs = len(job_rows)
    if total_jobs == 0:
        personal_empty = _build_personal_insights(
            db=db,
            user_id=user_id,
            field=field,
            remote_only=remote_only,
            job_rows=[],
            market_avg_experience=None,
        )
        return MarketInsightsResponse(
            kpis=KPIBlock(
                total_jobs=0,
                remote_jobs=0,
                remote_share_pct=0.0,
                avg_min_experience=None,
                top_field=None,
            ),
            available_fields=available_fields,
            by_field=[],
            by_experience=[],
            top_skills=[],
            match_summary=match_summary,
            top_missing_skills=top_missing_skills,
            personal=personal_empty,
        )

    remote_jobs = sum(1 for row in job_rows if bool(row.is_remote))
    exp_values = [
        float(row.min_experience) for row in job_rows if row.min_experience is not None
    ]
    avg_min_experience = (
        round(sum(exp_values) / len(exp_values), 1) if exp_values else None
    )

    field_counter: Counter[str] = Counter(row.field_clean for row in job_rows)
    top_field = field_counter.most_common(1)[0][0] if field_counter else None

    by_field = [
        FieldStat(
            field=field_name,
            count=count,
            pct=round((count / total_jobs) * 100, 1),
        )
        for field_name, count in field_counter.most_common(ANALYTICS_TOP_FIELDS_LIMIT)
    ]

    tier_labels = [label for label, _, _ in ANALYTICS_EXPERIENCE_TIERS] + [
        ANALYTICS_UNSPECIFIED_TIER
    ]
    tier_counter: Counter[str] = Counter(
        classify_experience_tier(row.min_experience) for row in job_rows
    )
    by_experience = [
        ExperienceStat(
            tier=tier,
            count=tier_counter[tier],
            pct=round((tier_counter[tier] / total_jobs) * 100, 1),
        )
        for tier in tier_labels
    ]

    skill_counter: Counter[str] = Counter()
    for row in job_rows:
        for skill in set(parse_skills(row.required_skills)):
            skill_counter[skill] += 1

    top_skills = [
        SkillStat(
            skill=skill,
            count=count,
            pct=round((count / total_jobs) * 100, 1),
        )
        for skill, count in skill_counter.most_common(ANALYTICS_TOP_SKILLS_LIMIT)
    ]

    personal = _build_personal_insights(
        db=db,
        user_id=user_id,
        field=field,
        remote_only=remote_only,
        job_rows=job_rows,
        market_avg_experience=avg_min_experience,
    )

    return MarketInsightsResponse(
        kpis=KPIBlock(
            total_jobs=total_jobs,
            remote_jobs=remote_jobs,
            remote_share_pct=round((remote_jobs / total_jobs) * 100, 1),
            avg_min_experience=avg_min_experience,
            top_field=top_field,
        ),
        available_fields=available_fields,
        by_field=by_field,
        by_experience=by_experience,
        top_skills=top_skills,
        match_summary=match_summary,
        top_missing_skills=top_missing_skills,
        personal=personal,
    )
