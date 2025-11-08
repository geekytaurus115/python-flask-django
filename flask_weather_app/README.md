## Weather App (Flask)

This project is a simple weather dashboard that lets you look up real-time conditions for any city using the free OpenWeatherMap API. It stores recent searches in a SQLite database so you can quickly revisit previous lookups.


---

## How It Looks
![Weather app screenshot](imgs/app_ss.png)

---


---

## Features
- City search form with server-side validation.
- Live weather fetch from OpenWeatherMap (temperature in °C, humidity, condition, icon).
- Stores recent search history in SQLite and shows the latest unique results.
- Bootstrap 5 UI with responsive cards and tables.
- Flask CLI command to initialise the database.
- Automated tests covering the weather service, routes, and CLI command.

---

## Tech Stack
- **Language**: Python 3.11+
- **Web framework**: Flask 3.0.3
- **HTTP client**: requests 2.32.3
- **Environment management**: python-dotenv 1.0.1
- **ORM**: SQLAlchemy 2.0.25
- **CLI utilities**: click 8.1.7 (bundled with Flask)
- **Testing**: pytest 8.3.3, responses 0.25.3
- **Linting**: ruff 0.5.5
- **Frontend**: Bootstrap 5.3.3 (CDN)

Dependency versions are pinned in `requirements.txt`.

---

## Quick Start

```powershell
# 1. Create and activate a virtual environment
python -m venv weather_venv
. .\weather_venv\Scripts\Activate.ps1  # PowerShell

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment template and fill secrets
copy env.example .env   # see README note below if env.example not present

# 4. Set your OpenWeatherMap API key in .env

# 5. Initialize the database
flask --app app init-db

# 6. Run the development server
flask --app app --debug run
```

Open http://127.0.0.1:5000/ in your browser.

---

## Environment Variables
Create a `.env` file in the project root (or export variables manually):

```
OPENWEATHER_API_KEY=your_openweather_api_key_here
FLASK_SECRET_KEY=change-me
# Optional:
# DATABASE_URL=sqlite:///absolute/path/to/weather.db
# RECENT_SEARCH_LIMIT=5
# REQUEST_TIMEOUT_SECONDS=10
```

> ℹ️ Some environments block creation of files starting with a dot. If `.env.example` is missing, create the `.env` file manually using the keys above.

The repository includes `.flaskenv` as a convenience so `flask run` defaults to the app package.

---

## Project Structure

```
weather_app/
├── app/
│   ├── __init__.py          # Flask application factory
│   ├── db.py                # Database models & helpers
│   ├── routes.py            # Blueprints and view logic
│   ├── weather.py           # OpenWeatherMap integration
│   ├── templates/
│   │   ├── base.html
│   │   └── index.html
│   └── static/
│       └── styles.css
├── tests/                   # pytest suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_cli.py
│   ├── test_routes.py
│   └── test_weather_service.py
├── main.py                # Optional entrypoint (python main.py)
├── PLAN.md                  # Implementation plan
├── INIT.md / DB.md / ROUTES.md / WEATHER.md / CONFIG.md
├── requirements.txt
└── README.md
```

---

## Database & CLI
- Default database: `instance/weather.db` (auto-created).
- Run `flask --app app init-db` to create/recreate tables.
- Use `python main.py` to start the server without Flask CLI if preferred.

---

## Testing & Quality

```bash
# Run tests
pytest

# Lint (after installing ruff)
ruff check .

# Verify dependency health
pip check
```

## Development Tips
- Obtain a free API key at https://openweathermap.org/api.
- For alternate units (°F), update the `units` parameter and adjust UI labels.
- Consider adding caching or rate-limit handling if scaling beyond hobby usage.
- Deployment-friendly options include Render, Railway, or other free-tier platforms supporting Flask + SQLite.

---

## License
This project is provided as-is for learning purposes. Adapt or extend it to fit your needs.

