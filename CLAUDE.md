# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands
- **Run Application**: `python app.py` (runs on port 5001)
- **Run Tests**: `pytest`
- **Install Dependencies**: `pip install -r requirements.txt`

## Architecture & Structure
The project is a Python Flask web application for expense tracking.

### High-Level Structure
- `app.py`: The main application entry point, containing route definitions and Flask configuration.
- `database/`: Contains database utility functions.
    - `db.py`: Intended for database connection management (`get_db`), initialization (`init_db`), and seeding (`seed_db`) using SQLite.
- `static/`: Holds static assets.
    - `css/`: Stylesheets.
    - `js/`: Client-side JavaScript.
- `templates/`: Jinja2 HTML templates for the application's views (landing, login, register, terms, privacy).
- `requirements.txt`: Project dependencies (Flask, Pytest).

### Key Implementation Details
- **Database**: Uses SQLite for data storage.
- **Port**: The application is configured to run on port 5001 by default.
- **State**: The project is currently in an early stage of development, with several placeholder routes awaiting implementation (logout, profile, expense management).
