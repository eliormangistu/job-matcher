import os
import subprocess
import sys
from pathlib import Path

from app.core.security.cookies import ACCESS_TOKEN_COOKIE
from app.core.security.token.jwt import create_access_token
from app.models.cv import CV
from app.models.job import Job
from app.models.user import User


BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_market_insights_is_public_without_personal_data(client, db):
    db.add(
        Job(
            airtable_id="public-job",
            title="Software Engineer",
            company="Example",
            field="Software Engineering",
            remote=True,
            min_experience=2,
            required_skills=["Python"],
        )
    )
    db.commit()

    response = client.get("/analytics/market_insights")

    assert response.status_code == 200
    assert response.json()["data"]["kpis"]["total_jobs"] == 1
    assert response.json()["data"]["personal"] is None


def test_market_insights_uses_cookie_user_not_query_user_id(client, db):
    user_a = User(email="user-a@example.com", name="User A", google_id=None)
    user_b = User(email="user-b@example.com", name="User B", google_id=None)
    db.add_all([user_a, user_b])
    db.commit()
    db.refresh(user_a)
    db.refresh(user_b)

    db.add_all(
        [
            CV(
                user_id=user_a.id,
                filename="user-a-cv.pdf",
                file_type="application/pdf",
                skills=["Python"],
                job_titles=[],
                education=[],
                languages=[],
                industries=[],
                years_of_experience=3,
            ),
            CV(
                user_id=user_b.id,
                filename="user-b-private-cv.pdf",
                file_type="application/pdf",
                skills=["PrivateSkill"],
                job_titles=[],
                education=[],
                languages=[],
                industries=[],
                years_of_experience=30,
            ),
        ]
    )
    db.commit()
    client.cookies.set(
        ACCESS_TOKEN_COOKIE,
        create_access_token(user_id=user_a.id),
    )

    response = client.get(
        "/analytics/market_insights",
        params={"user_id": user_b.id},
    )

    assert response.status_code == 200
    personal = response.json()["data"]["personal"]
    assert personal["cv_filename"] == "user-a-cv.pdf"
    assert personal["user_experience_years"] == 3
    assert personal["user_skills_count"] == 1


def test_prod_config_rejects_empty_jwt_secret():
    env = os.environ.copy()
    env["JWT_SECRET_KEY"] = ""

    result = subprocess.run(
        [sys.executable, "-c", "import config.prod_config"],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "JWT_SECRET_KEY must be configured in production" in result.stderr


def test_dev_config_imports_with_empty_jwt_secret():
    env = os.environ.copy()
    env["JWT_SECRET_KEY"] = ""

    result = subprocess.run(
        [sys.executable, "-c", "import config.dev_config"],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
