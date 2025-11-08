"""Flask routes handling weather lookups and UI rendering."""

from __future__ import annotations

from flask import Blueprint, current_app, flash, render_template, request

from .db import get_recent_searches, save_recent_search
from .weather import determine_theme, get_current_weather

weather_bp = Blueprint("weather", __name__)


@weather_bp.route("/", methods=["GET", "POST"])
def index():
    """Render the landing page with weather lookup form and results."""
    weather_data: dict[str, object] | None = None
    error: str | None = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if not city:
            error = "Please enter a city name."
        else:
            result = get_current_weather(city)
            if result.get("success"):
                weather_data = result["data"]
                save_recent_search(weather_data)
                flash(
                    f"Latest weather for {weather_data['city']} saved successfully.",
                    "success",
                )
            else:
                error = result.get("error") or "Unable to fetch weather data."

    recent_searches = get_recent_searches(
        limit=current_app.config.get("RECENT_SEARCH_LIMIT", 5)
    )

    if weather_data is None and recent_searches:
        fallback = recent_searches[0]
        fallback["theme"] = determine_theme(
            fallback.get("description", ""), fallback.get("icon")
        )
        weather_data = fallback

    return render_template(
        "index.html",
        weather=weather_data,
        recent_searches=recent_searches,
        error=error,
    )


