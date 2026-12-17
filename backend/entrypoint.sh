#!/usr/bin/env bash
set -e

uv run alembic upgrade head
uv run python scripts/seed_database.py
exec uv run uvicorn main:app --host 0.0.0.0 --port 8000
