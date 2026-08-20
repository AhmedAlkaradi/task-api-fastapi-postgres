# task-api-fastapi-postgres

A REST API for managing tasks, built with FastAPI and PostgreSQL. Each user's tasks are isolated behind JWT authentication.

## What's here

```
app/
  main.py        — FastAPI app, router registration
  config.py      — settings via pydantic-settings (.env or env vars)
  database.py    — SQLAlchemy engine, session factory, Base
  deps.py        — JWT decode dependency (get_current_user)
  models/
    user.py      — User table
    task.py      — Task table (soft delete, status enum)
  schemas/
    user.py      — UserCreate, UserOut, Token
    task.py      — TaskCreate, TaskUpdate, TaskOut
  routers/
    auth.py      — POST /auth/register, POST /auth/login
    tasks.py     — GET/POST/PATCH/DELETE /tasks
alembic/         — database migrations
```

## Run locally

```bash
cp .env.example .env
# edit .env with your Postgres credentials

pip install -r requirements.txt

alembic upgrade head

uvicorn app.main:app --reload
```

OpenAPI docs available at `http://localhost:8000/docs`.

## Stack

- Python 3.12
- FastAPI 0.111
- SQLAlchemy 2 + Alembic
- PostgreSQL (psycopg2)
- JWT via python-jose, passwords via passlib/bcrypt
