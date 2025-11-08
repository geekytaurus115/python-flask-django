"""Database helpers for persisting recent weather searches."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional

import click
from flask import current_app
from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, scoped_session, sessionmaker

from .weather import determine_theme


class Base(DeclarativeBase):
    """Base class for ORM models."""


SessionLocal: scoped_session | None = None


class RecentSearch(Base):
    """ORM model representing a saved weather lookup."""

    __tablename__ = "recent_searches"

    id = Column(Integer, primary_key=True)
    city = Column(String(120), nullable=False)
    temperature_c = Column(Float, nullable=False)
    humidity = Column(Integer, nullable=False)
    description = Column(String(160), nullable=False)
    icon = Column(String(8), nullable=True)
    searched_at = Column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
    )


def init_app(app) -> None:
    """Initialise database engine and session factory; attach to app context."""
    global SessionLocal

    database_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    engine = create_engine(database_uri, future=True)

    SessionLocal = scoped_session(
        sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    )

    Base.metadata.create_all(engine)

    app.extensions["weather_db_engine"] = engine
    app.extensions["weather_db_session"] = SessionLocal

    @app.teardown_appcontext
    def remove_session(exception: Optional[BaseException] = None) -> None:
        if SessionLocal is not None:
            SessionLocal.remove()

    @app.cli.command("init-db")
    def init_db_command() -> None:
        """Create or refresh database tables."""
        Base.metadata.create_all(engine)
        click.echo("Database initialised.")


@contextmanager
def session_scope() -> Iterator[Session]:
    """Provide a transactional scope around database operations."""
    session_factory = current_app.extensions.get("weather_db_session")
    if session_factory is None:
        raise RuntimeError("Database session has not been initialised. Call init_app first.")

    session: Session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def save_recent_search(weather: Dict[str, Any]) -> None:
    """Persist a successfully retrieved weather lookup."""
    with session_scope() as session:
        record = RecentSearch(
            city=weather.get("city", ""),
            temperature_c=float(weather.get("temperature_c", 0.0)),
            humidity=int(weather.get("humidity", 0)),
            description=str(weather.get("description", "")),
            icon=weather.get("icon"),
        )
        session.add(record)


def get_recent_searches(limit: int = 5) -> List[Dict[str, Any]]:
    """Return recent weather lookups ordered by newest first."""
    session_factory = current_app.extensions.get("weather_db_session")
    if session_factory is None:
        raise RuntimeError("Database session has not been initialised. Call init_app first.")

    session = session_factory()
    try:
        stmt = select(RecentSearch).order_by(RecentSearch.searched_at.desc())
        results = session.execute(stmt).scalars().all()

        unique_entries: List[RecentSearch] = []
        seen_cities: set[str] = set()
        target = max(limit, 1)

        for row in results:
            key = row.city.strip().lower()
            if key in seen_cities:
                continue
            seen_cities.add(key)
            unique_entries.append(row)
            if len(unique_entries) >= target:
                break

        return [
            {
                "city": row.city,
                "temperature_c": row.temperature_c,
                "humidity": row.humidity,
                "description": row.description,
                "icon": row.icon,
                "searched_at": row.searched_at,
                "theme": determine_theme(row.description, row.icon),
            }
            for row in unique_entries
        ]
    except SQLAlchemyError as exc:
        current_app.logger.error("Failed to fetch recent searches: %s", exc)
        return []
    finally:
        session.close()


