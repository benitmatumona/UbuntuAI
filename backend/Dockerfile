FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
# Railway/Render inject $PORT at runtime and expect the app to bind to it;
# fall back to 8000 for local docker-compose use where PORT isn't set.
# Migrations run automatically on every boot (idempotent, safe to repeat)
# so there's no separate manual migration step after each deploy.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
