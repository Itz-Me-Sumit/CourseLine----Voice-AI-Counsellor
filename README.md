# CourseLine - Voice AI Counsellor

A voice AI course counsellor that answers course questions, captures lead details and hands callers to a human counsellor with context.

## Status
Work in progress. The agent is tested in text mode. Live phone calls through Twilio Conversation Relay are not tested yet.

## Stack
Django, Django Channels, React, SQLite, OpenRouter, Twilio

## Run locally
Create a `.env` file with: `DJANGO_SECRET_KEY`, `OPENROUTER_API_KEY`, `LLM_MODEL`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `TWILIO_AUTH_TOKEN`, `PUBLIC_HOST`

```bash
uv sync
cd backend
uv run python manage.py migrate
uv run python manage.py seed_courses
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

## Tests
```bash
uv run python manage.py test
uv run python manage.py evaluate
```