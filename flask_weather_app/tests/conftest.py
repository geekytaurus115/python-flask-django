from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from app import create_app
from app.db import Base


@pytest.fixture
def app(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Create a Flask app instance configured for tests."""
    database_url = f"sqlite:///{tmp_path / 'test.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test-key")
    monkeypatch.setenv("FLASK_SECRET_KEY", "test-secret")

    app = create_app("config.TestingConfig")

    with app.app_context():
        engine = app.extensions["weather_db_engine"]
        Base.metadata.create_all(engine)
        yield app


@pytest.fixture
def client(app):
    """Return Flask test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Return CLI runner for invoking Flask commands."""
    return app.test_cli_runner()

