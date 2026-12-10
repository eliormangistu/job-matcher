from unittest.mock import patch

from app.models.job import Job
from app.schemas.cv import CvCandidateProfile
from app.schemas.job import JobAnalysisBatch, JobAnalysisItem
from app.services.matching.matcher import rank_jobs


def make_job(job_id: int, required_skills: list[str]) -> Job:
    return Job(
        id=job_id,
        airtable_id=f"job-{job_id}",
        title="Backend Engineer",
        company="Example",
        location=["Tel Aviv"],
        remote=True,
        description="Build backend services.",
        requirements="Python and backend development",
        min_experience=3,
        required_skills=required_skills,
    )


def test_rank_jobs_orders_the_best_match_first():
    profile = CvCandidateProfile(
        skills=["Python", "FastAPI", "PostgreSQL"],
        roles=["Backend Engineer"],
        years_of_experience=4,
    )

    best_match = Job(
        id=1,
        airtable_id="match-1",
        title="Backend Engineer",
        company="Example",
        location=["Tel Aviv"],
        remote=True,
        description="Build Python and FastAPI services with PostgreSQL.",
        requirements="Python, FastAPI, PostgreSQL",
        min_experience=3,
        required_skills=[],
    )

    weaker_match = Job(
        id=2,
        airtable_id="match-2",
        title="Frontend Engineer",
        company="Example",
        location=["Tel Aviv"],
        remote=True,
        description="Build user interfaces with Python integrations.",
        requirements="Python, React",
        min_experience=5,
        required_skills=[],
    )

    with patch(
        "app.services.matching.matcher.analyze_jobs",
    ) as mock_analyze:
        mock_analyze.return_value = JobAnalysisBatch(
            jobs=[
                JobAnalysisItem(
                    job_id=1,
                    required_skills=["Python", "FastAPI", "PostgreSQL"],
                ),
            ]
        )

        matches = rank_jobs(
            profile,
            [weaker_match, best_match],
        )

        assert [match.job.title for match in matches] == [
            "Backend Engineer",
        ]

        assert matches[0].job_id == 1
        assert matches[0].score == 100
        assert matches[0].matched_skills == [
            "Python",
            "FastAPI",
            "PostgreSQL",
        ]
        assert matches[0].missing_skills == []

        mock_analyze.assert_called_once()


def test_rank_jobs_reuses_saved_skills_without_calling_gemini():
    profile = CvCandidateProfile(
        skills=["Python"],
        roles=["Backend Engineer"],
        years_of_experience=4,
    )
    job = make_job(1, ["Python"])

    with patch("app.services.matching.matcher.analyze_jobs") as mock_analyze:
        matches = rank_jobs(profile, [job])

    mock_analyze.assert_not_called()
    assert len(matches) == 1
    assert matches[0].job.required_skills == ["Python"]


def test_rank_jobs_analyzes_only_eligible_jobs_without_saved_skills():
    profile = CvCandidateProfile(
        skills=["Python"],
        roles=["Backend Engineer"],
        years_of_experience=4,
    )
    saved_job = make_job(1, ["Python"])
    new_job = make_job(2, [])

    with patch(
        "app.services.matching.matcher.analyze_jobs",
    ) as mock_analyze:
        mock_analyze.return_value = JobAnalysisBatch(
            jobs=[
                JobAnalysisItem(
                    job_id=new_job.id,
                    required_skills=["Python"],
                ),
            ]
        )

        matches = rank_jobs(profile, [saved_job, new_job])

    analyzed_jobs = mock_analyze.call_args.args[0]
    assert [job.job_id for job in analyzed_jobs] == [new_job.id]
    assert saved_job.required_skills == ["Python"]
    assert new_job.required_skills == ["Python"]
    assert {match.job_id for match in matches} == {saved_job.id, new_job.id}
