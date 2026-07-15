import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import base_models  # noqa: F401 — registers all models with SQLAlchemy
from app.routers import households, municipalities, recommendations, auth, waste
from app.middleware.audit_log import AuditLogMiddleware
from app.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")

app = FastAPI(title="UbuntuAI API")

# Comma-separated list of origins allowed to call this API, e.g.
# "https://ubuntuai-frontend.up.railway.app,http://localhost:5173"
# Defaults to the local Vite dev server if unset.
_cors_origins = os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173")
allow_origins = [origin.strip() for origin in _cors_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(AuditLogMiddleware)

app.include_router(auth.router)
app.include_router(households.router)
app.include_router(municipalities.router)
app.include_router(recommendations.router)
app.include_router(waste.router)


@app.on_event("startup")
def _on_startup():
    # Set RESEARCH_AUTO_REFRESH=false to disable (e.g. in tests, or if you'd
    # rather trigger scripts/seed_knowledge.py manually / via an external
    # scheduled job instead of an in-process one).
    if os.getenv("RESEARCH_AUTO_REFRESH", "true").lower() == "true":
        interval = int(os.getenv("RESEARCH_REFRESH_INTERVAL_HOURS", "6"))
        start_scheduler(interval_hours=interval)


@app.on_event("shutdown")
def _on_shutdown():
    stop_scheduler()


@app.get("/health")
def health_check():
    return {"status": "ok"}
