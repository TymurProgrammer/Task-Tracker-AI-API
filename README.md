# Task Tracker AI API

A REST API for personal task management with AI-generated task summaries.
Built with FastAPI, PostgreSQL and the Gemini API.

## Features

- JWT authentication (access and refresh tokens)
- CRUD for tasks with pagination; every user sees only their own tasks
- `POST /tasks/{id}/summarize` returns a short AI summary of a task (Gemini)
- Input validation, database migrations (Alembic), Docker setup, automated tests

## Tech stack

Python 3.13, FastAPI, SQLAlchemy 2 (async), PostgreSQL, Alembic,
Pydantic, Gemini API (`google-genai`), uv, Docker Compose, pytest.

## Quick start

```bash
cp .env.example .env      # then fill in SECRET_KEY, GEMINI_API_KEY, GEMINI_MODEL
docker compose up --build
```

- API docs (Swagger): http://127.0.0.1:8000/docs
- Adminer (database UI): http://127.0.0.1:8080

Migrations run automatically on startup.

## Example requests

```bash
# register
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "me@example.com", "username": "me", "password": "password123"}'

# login (form data; the username field is the email)
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=me@example.com&password=password123"

# create a task
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Write essay", "description": "Global warming"}'

# summarize it
curl -X POST http://127.0.0.1:8000/tasks/1/summarize \
  -H "Authorization: Bearer <access_token>"
```

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get access and refresh tokens |
| POST | `/tasks` | Create a task |
| GET | `/tasks?skip=0&limit=20` | List your tasks |
| GET | `/tasks/{id}` | Get one task |
| PATCH | `/tasks/{id}` | Update some fields |
| DELETE | `/tasks/{id}` | Delete a task |
| POST | `/tasks/{id}/summarize` | AI summary of a task |

## Running tests

```bash
docker compose up -d db
docker compose exec db createdb -U tasks task_tracker_test   # first time only
uv run pytest -v
```

The AI client is replaced with a fake one in tests, so no real API calls are made.

## Note

Task text is sent to the Gemini API. Do not store personal data in tasks.