"""Flask application factory for the weather app."""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv
from flask import Flask

from .db import init_app as init_db
from .routes import weather_bp


def create_app(config_object: Optional[str] = None) -> Flask:
    """Create and configure the Flask application."""
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "dev"),
        SQLALCHEMY_DATABASE_URI=(
            os.getenv("DATABASE_URL")
            or f"sqlite:///{os.path.join(app.instance_path, 'weather.db')}"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        OPENWEATHER_API_KEY=os.getenv("OPENWEATHER_API_KEY", ""),
    )

    config_path = config_object or os.getenv("FLASK_CONFIG")
    if config_path:
        app.config.from_object(config_path)

    os.makedirs(app.instance_path, exist_ok=True)

    init_db(app)

    app.register_blueprint(weather_bp)

    @app.route("/health", methods=["GET"])
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return app
