"""Configuration settings for the Flask weather application."""

from __future__ import annotations

import os


class Config:
    """Base configuration shared across environments."""

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev")
    TESTING = False
    DEBUG = False
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    RECENT_SEARCH_LIMIT = int(os.getenv("RECENT_SEARCH_LIMIT", "5"))
    REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "10"))

    @staticmethod
    def init_app(app) -> None:  # pragma: no cover - hook for subclasses
        """Hook for environment-specific initialization."""
        return None


class DevelopmentConfig(Config):
    """Configuration for local development."""

    DEBUG = True


class TestingConfig(Config):
    """Configuration for automated tests."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Configuration for deployed environments."""

    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "dev": DevelopmentConfig,
    "testing": TestingConfig,
    "test": TestingConfig,
    "production": ProductionConfig,
    "prod": ProductionConfig,
    "default": Config,
}


database_url = os.getenv("DATABASE_URL")
if database_url:
    Config.SQLALCHEMY_DATABASE_URI = database_url


