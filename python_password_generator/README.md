# Password Generator

This is a minimal Flask app that generates secure passwords with a cool UI.

## How It Looks
![App screenshot](imgs/app_ss.png)

## Features
- Adjustable password length (4–50 characters).
- Optional uppercase letters, digits, and symbols.
- Single-page interface built with custom CSS.

## Requirements
- Python 3.10+ (tested on Windows 10).
- flask

## Setup
1. Clone the repository and enter the folder:
   ```bash
   git clone <repo-url>
   cd python_password_generator
   ```
2. Install dependencies (for a fresh environment):
   ```bash
   python -m pip install flask
   ```
3. Run the Flask server:
   ```bash
   flask --app app run
   or
   python app.py
   ```
4. Open your browser to `http://127.0.0.1:5000`.

## Project Structure
- `app.py` – Flask routes and form handling.
- `generate.py` – Password generation logic.
- `templates/index.html` – HTML template for the UI.
- `static/styles.css` – UI theme.

## Customization
- Modify `generate.py` to tweak character sets or add new options.
- Update `static/styles.css` to adjust the theme colors or layout.

