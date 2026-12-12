import os
from unittest.mock import patch

os.environ["APP_ENV"] = "test"

import pytest
from contentful import Client
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security.cookies import (
    ACCESS_TOKEN_COOKIE,
    CSRF_TOKEN_COOKIE,
)
from app.core.security.csrf import generate_csrf_token
from app.core.security.token.jwt import create_access_token
from app.db.session import Base, get_db
from app.models.user import User

patch.object(Client, "content_types", return_value=[]).start()

from app.main import app
from app.services.auth import verify_google_token

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db, monkeypatch):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[verify_google_token] = lambda: {"sub": "test-user"}

    monkeypatch.setattr(
        "app.middleware.rate_limit.is_allowed",
        lambda client_id: True,
    )

    yield TestClient(app)

    app.dependency_overrides.clear()


@pytest.fixture
def authenticated_client(client, db):
    user = User(
        email="test@example.com",
        name="Test User",
        google_id=None,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(user_id=user.id)
    csrf_token = generate_csrf_token()

    client.cookies.set(ACCESS_TOKEN_COOKIE, access_token)
    client.cookies.set(CSRF_TOKEN_COOKIE, csrf_token)

    client.headers.update(
        {
            "X-CSRF-Token": csrf_token,
        }
    )

    return client
