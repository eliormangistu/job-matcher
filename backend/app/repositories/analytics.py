from typing import Optional

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.config import ANALYTICS_UNSPECIFIED_TIER
from app.core.logger import ServiceLogger
from app.models.job import Job

logger = ServiceLogger("analytics_repository")


def get_available_fields_with_counts(
    db: Session,
) -> list[tuple[str, int]]:
    logger.info(
        "Fetching available job fields with counts",
        action="get_available_fields_with_counts",
    )

    rows = db.execute(
        text("""
            SELECT COALESCE(NULLIF(TRIM(field), ''), :unspecified) AS f, COUNT(*) AS cnt
            FROM jobs
            GROUP BY 1
            ORDER BY cnt DESC
        """),
        {"unspecified": ANALYTICS_UNSPECIFIED_TIER},
    ).fetchall()

    return [(row.f, int(row.cnt)) for row in rows]


def get_filtered_jobs(
    db: Session,
    field: Optional[str] = None,
    remote_only: bool = False,
):
    logger.info(
        "Fetching filtered jobs for analytics",
        action="get_filtered_jobs",
        field=field,
        remote_only=remote_only,
    )

    where_clauses: list[str] = []
    params: dict = {"unspecified": ANALYTICS_UNSPECIFIED_TIER}

    if field and field != "All":
        where_clauses.append("COALESCE(NULLIF(TRIM(field), ''), :unspecified) = :field")
        params["field"] = field

    if remote_only:
        where_clauses.append("COALESCE(remote, FALSE) IS TRUE")

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    return db.execute(
        text(f"""
            SELECT
                id,
                COALESCE(NULLIF(TRIM(field), ''), :unspecified) AS field_clean,
                COALESCE(remote, FALSE) AS is_remote,
                min_experience,
                required_skills
            FROM jobs
            {where_sql}
        """),
        params,
    ).fetchall()


def get_filtered_match_rows(
    db: Session,
    field: Optional[str] = None,
    remote_only: bool = False,
):
    logger.info(
        "Fetching filtered CV match rows for analytics",
        action="get_filtered_match_rows",
        field=field,
        remote_only=remote_only,
    )

    return db.execute(
        text("""
            SELECT m.score, m.missing_skills
            FROM cv_matches m
            JOIN jobs j ON j.id = m.job_id
            WHERE (:field IS NULL OR :field = 'All' OR COALESCE(NULLIF(TRIM(j.field), ''), :unspecified) = :field)
              AND (:remote_only IS FALSE OR COALESCE(j.remote, FALSE) IS TRUE)
        """),
        {
            "field": field,
            "remote_only": remote_only,
            "unspecified": ANALYTICS_UNSPECIFIED_TIER,
        },
    ).fetchall()


def get_jobs_by_ids(
    db: Session,
    job_ids: list[int],
) -> list[Job]:
    if not job_ids:
        return []

    logger.info(
        "Fetching jobs by ids for personal match enrichment",
        action="get_jobs_by_ids",
        count=len(job_ids),
    )

    return list(db.scalars(select(Job).where(Job.id.in_(job_ids))).all())
