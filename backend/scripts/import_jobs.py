import json
from datetime import datetime
from pathlib import Path

from app.cache.jobs import delete_cached_jobs
from app.core.logger import ServiceLogger
from app.db.session import SessionLocal
from app.models.cv_match import CVMatch
from app.models.job import Job

logger = ServiceLogger("job_import")

INPUT_FILE = Path(__file__).resolve().parents[1] / "data" / "exports" / "jobs.json"


def import_jobs():
    logger.info(
        "Job import started",
        action="import_jobs",
        input_file=str(INPUT_FILE),
    )

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Jobs file not found: {INPUT_FILE}")

    with open(INPUT_FILE, encoding="utf-8") as f:
        jobs_data = json.load(f)

    if not isinstance(jobs_data, list) or not jobs_data:
        raise ValueError(
            "Jobs import aborted: input file is empty or invalid. "
            "Existing jobs were not modified."
        )

    imported_airtable_ids = set()

    for job_data in jobs_data:
        airtable_id = job_data.get("airtable_id") or job_data.get("id")

        if not airtable_id:
            raise ValueError("A job is missing its Airtable record ID.")

        airtable_id = str(airtable_id)

        if airtable_id in imported_airtable_ids:
            raise ValueError(f"Duplicate Airtable ID: {airtable_id}")

        imported_airtable_ids.add(airtable_id)

        if not job_data.get("title") or not job_data.get("company"):
            raise ValueError(f"Job {airtable_id} is missing title or company.")

    logger.info(
        "Jobs file validated",
        action="validate_jobs",
        count=len(jobs_data),
    )

    db = SessionLocal()

    created_count = 0
    updated_count = 0
    deleted_count = 0

    try:
        for job_data in jobs_data:
            airtable_id = str(job_data.get("airtable_id") or job_data.get("id"))

            posted = (
                datetime.fromisoformat(job_data["posted"].replace("Z", "+00:00"))
                .date()
                .isoformat()
                if job_data.get("posted")
                else None
            )

            job_fields = {
                "job_id": job_data.get("job_id"),
                "title": job_data.get("title"),
                "company": job_data.get("company"),
                "location": job_data.get("location"),
                "remote": False,
                "description": job_data.get("job_description"),
                "url": job_data.get("position_link"),
                "field": job_data.get("field"),
                "company_industry": job_data.get("company_industry"),
                "min_experience": job_data.get("min_experience"),
                "requirements": job_data.get("requirements"),
                "language_requirement": job_data.get("language_requirement"),
                "education_requirements": job_data.get("education_requirements"),
                "posted": posted,
                "required_skills": job_data.get("required_skills") or [],
            }

            job = db.query(Job).filter(Job.airtable_id == airtable_id).first()

            if job:
                for key, value in job_fields.items():
                    setattr(job, key, value)

                updated_count += 1

            else:
                db.add(
                    Job(
                        airtable_id=airtable_id,
                        **job_fields,
                    )
                )
                created_count += 1

        jobs_to_delete = (
            db.query(Job).filter(~Job.airtable_id.in_(imported_airtable_ids)).all()
        )

        deleted_count = len(jobs_to_delete)
        job_ids_to_delete = [job.id for job in jobs_to_delete]

        if job_ids_to_delete:
            db.query(CVMatch).filter(CVMatch.job_id.in_(job_ids_to_delete)).delete(
                synchronize_session=False
            )

            for job in jobs_to_delete:
                db.delete(job)

        db.commit()
        delete_cached_jobs()

        logger.info(
            "Job import completed",
            action="import_jobs",
            created_count=created_count,
            updated_count=updated_count,
            deleted_count=deleted_count,
            total_jobs=len(jobs_data),
        )

        print(f"Created: {created_count}")
        print(f"Updated: {updated_count}")
        print(f"Deleted: {deleted_count}")
        print(f"Imported {created_count + updated_count} jobs successfully.")

    except Exception:
        db.rollback()
        logger.exception(
            "Job import failed",
            action="import_jobs",
        )
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_jobs()
