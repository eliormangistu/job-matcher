import pytest

from app.db.session import engine


@pytest.mark.integration
def test_database_connection():
    with engine.connect() as connection:
        assert connection is not None
