# Local Demo – Flask + SQLite Reference Application

> **Note:** This local application uses SQLite for development, testing, and demonstration. It is separate from the Microsoft Dataverse cloud implementation.

## Setup on Windows (PowerShell)

```powershell
cd d:\personal\Helpdesk_Ticket_Lite\local-demo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

> Replace `SECRET_KEY` in `.env` with a strong random value before running locally.

## Initialize & Seed the Database

```powershell
python db.py
python seed.py
```

## Run the Web Application

```powershell
python -m flask --app app run
```

Then open `http://127.0.0.1:5000` in your browser.

### Demo Accounts (Seeded with `werkzeug.security.generate_password_hash`)
Default password (or `DEMO_DEFAULT_PASSWORD` env var): `HelpdeskDemo!2026`
- **Admin:** `admin` (`admin.demo@example.com`)
- **Technicians:** `arun.demo`, `rahul.demo`, `anjali.demo`, `neha.demo`
- **Requesters:** `demo.user`, `priya.nair`

## Run Tests

```powershell
python -m pytest -v
```
