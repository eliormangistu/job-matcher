from app.schemas.job import JobAnalysisBatch, JobAnalysisItem
from app.schemas.requests.job import JobAnalysisRequest
from app.core.logger import ServiceLogger
from app.integrations.gemini.client import gemini_generate_content


logger = ServiceLogger("job_analyzer")

BATCH_SIZE = 20


def analyze_jobs(
    jobs: list[JobAnalysisRequest],
) -> JobAnalysisBatch:
    logger.info(
        "Job AI analysis started",
        action="analyze_jobs",
        jobs_count=len(jobs),
        batch_size=BATCH_SIZE,
    )

    all_results: list[JobAnalysisItem] = []

    for start in range(0, len(jobs), BATCH_SIZE):
        batch = jobs[start : start + BATCH_SIZE]

        jobs_text = "\n\n".join(
            f"""
Job ID: {job.job_id}

Job requirements:

{job.requirements or ""}
"""
            for job in batch
        )

        logger.info(
            "Analyzing job batch",
            action="analyze_job_batch",
            batch_number=(start // BATCH_SIZE) + 1,
            batch_jobs_count=len(batch),
        )

        response = gemini_generate_content(
            contents=[
                f"""
Analyze the following job requirements.

For each job, extract the required technical and professional skills.

Return one result for every Job ID.

Return only skills that are explicitly required, mentioned as requirements,
or clearly stated as bonus skills.

Do not include:

- company names
- job titles
- industries
- general descriptions
- responsibilities that are not skills

Normalize skill names where appropriate.

For example:

- K8s → Kubernetes
- GCP → Google Cloud Platform

Jobs:

{jobs_text}
"""
            ],
            response_schema=JobAnalysisBatch,
        )

        result = JobAnalysisBatch.model_validate_json(response.text)
        all_results.extend(result.jobs)

        logger.info(
            "Job batch analysis completed",
            action="analyze_job_batch",
            batch_number=(start // BATCH_SIZE) + 1,
            results_count=len(result.jobs),
        )

    logger.info(
        "Job AI analysis completed",
        action="analyze_jobs",
        jobs_count=len(jobs),
        results_count=len(all_results),
    )

    return JobAnalysisBatch(jobs=all_results)
