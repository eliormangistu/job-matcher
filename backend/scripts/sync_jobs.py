import sys

from app.db.session import SessionLocal
from app.core.exceptions import GeminiException
from app.ingestion.service import ingest_jobs
from app.services.cv_match import refresh_all_cv_matches
from scripts.import_jobs import import_jobs


def sync_jobs():
    print("Starting job sync...")

    ingest_jobs()
    print("Ingestion completed.")

    print("Importing jobs into PostgreSQL...")
    import_jobs()
    print("Job import completed.")

    print("Refreshing CV matches...")
    db = SessionLocal()

    try:
        refresh_all_cv_matches(db=db)

    except GeminiException as exc:
        print(f"WARNING: CV match refresh failed: {exc}")
        print("Job import succeeded, but CV matches were not refreshed.")
        return False

    finally:
        db.close()

    print("CV matches refreshed.")
    print("Job sync completed successfully.")
    return True


if __name__ == "__main__":
    success = sync_jobs()

    if not success:
        sys.exit(1)
