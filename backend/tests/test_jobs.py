import json
from unittest.mock import Mock

from app.cache import jobs as jobs_cache
from app.core import ErrorMessage, StatusCode, SuccessMessage
from app.models.job import Job
from scripts import import_jobs as import_jobs_script


def test_get_jobs(client, db, monkeypatch):
    monkeypatch.setattr(jobs_cache, "get_cached_jobs", lambda limit, offset: None)
    monkeypatch.setattr(
        jobs_cache,
        "set_cached_jobs",
        lambda jobs, limit, offset: None,
    )

    job = Job(
        airtable_id="test-job-1",
        title="Test Developer",
        company="Test Company",
        location=["Test Location"],
        remote=True,
        description="Test job",
        url="https://example.com/test",
    )

    db.add(job)
    db.commit()
    db.close()

    response = client.get("/jobs")

    assert response.status_code == StatusCode.OK

    body = response.json()

    assert body["success"] is True
    assert body["status_code"] == StatusCode.OK
    assert body["message"] == SuccessMessage.JOBS_RETRIEVED

    jobs = body["data"]["items"]

    assert len(jobs) == 1
    assert body["data"]["total"] == 1
    assert jobs[0]["title"] == "Test Developer"


def test_import_jobs_invalidates_cached_job_page(client, db, monkeypatch, tmp_path):
    cached_pages = {}
    redis_mock = Mock()
    redis_mock.get.side_effect = lambda key: cached_pages.get(key)
    redis_mock.set.side_effect = lambda key, value, ex: cached_pages.__setitem__(
        key, value
    )
    redis_mock.scan_iter.side_effect = lambda match: [
        key for key in cached_pages if key.startswith("jobs:page:")
    ]
    redis_mock.delete.side_effect = lambda *keys: [
        cached_pages.pop(key, None) for key in keys
    ]
    monkeypatch.setattr(jobs_cache, "redis_client", redis_mock)

    input_file = tmp_path / "jobs.json"
    input_file.write_text(
        json.dumps(
            [
                {
                    "airtable_id": "imported-job-1",
                    "title": "Imported Developer",
                    "company": "New Company",
                }
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(import_jobs_script, "INPUT_FILE", input_file)
    monkeypatch.setattr(import_jobs_script, "SessionLocal", lambda: db)

    initial_response = client.get("/jobs")
    assert initial_response.json()["data"]["total"] == 0

    db.close()
    import_jobs_script.import_jobs()

    response = client.get("/jobs")

    assert response.status_code == StatusCode.OK
    assert response.json()["data"]["total"] == 1
    assert response.json()["data"]["items"][0]["title"] == "Imported Developer"


def test_get_job_by_id_not_found(client):
    response = client.get("/jobs/999")

    assert response.status_code == StatusCode.NOT_FOUND

    assert response.json() == {
        "success": False,
        "status_code": StatusCode.NOT_FOUND,
        "message": ErrorMessage.JOB_NOT_FOUND,
        "data": None,
    }
