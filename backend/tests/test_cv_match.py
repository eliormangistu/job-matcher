from app.models.job import Job
from app.services import cv_match


def test_save_matches_flushes_job_skills_before_deleting_matches(
    db,
    monkeypatch,
):
    job = Job(
        airtable_id="job-1",
        title="Backend Engineer",
        company="Example",
        required_skills=[],
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    job.required_skills = ["Python"]
    monkeypatch.setattr(
        cv_match,
        "delete_by_cv_id",
        lambda **kwargs: None,
    )

    assert cv_match.save_matches(db=db, cv_id=1, matches=[]) == []
    assert not db.is_modified(job)

    db.expire(job)
    assert job.required_skills == ["Python"]
