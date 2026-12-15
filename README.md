# Checklist App

A Flask checklist application with task dates, overdue views, carry-forward automation, and optional Google Calendar synchronization.

## Setup

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Configure MySQL with environment variables:

```bash
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD=your-password
export MYSQL_DATABASE=checklist_db
```

Create the `tasks` table before starting the app. Place Google OAuth desktop credentials at `credentials.json` to enable Calendar sync.

```bash
python app.py
```

Open `http://127.0.0.1:5000`.