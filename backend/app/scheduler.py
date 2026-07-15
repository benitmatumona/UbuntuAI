"""
Phase 5 — periodic Research Agent refresh. Runs refresh_all_sources() +
embed_ingested_sources() on a schedule instead of only when someone
remembers to run scripts/seed_knowledge.py by hand.

For a hackathon/small deployment, an in-process APScheduler job (started
from main.py's startup event) is enough. For a real production deployment,
prefer an Azure Function on a timer trigger or a dedicated worker — an
in-process scheduler dies when the web process restarts/scales, which is
fine for one instance but not for multiple.
"""
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from app.db.session import SessionLocal
from app.agents import research_agent

logger = logging.getLogger("ubuntuai.scheduler")

_scheduler: BackgroundScheduler | None = None


def _run_refresh_job():
    db = SessionLocal()
    try:
        results = research_agent.refresh_all_sources(db)
        logger.info("scheduled research refresh: %s", results)
        embed_results = research_agent.embed_ingested_sources(db)
        logger.info("scheduled knowledge embed: %s", embed_results)
    except Exception:
        logger.exception("scheduled research refresh failed")
    finally:
        db.close()


def start_scheduler(interval_hours: int = 6):
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        _run_refresh_job,
        "interval",
        hours=interval_hours,
        id="research_agent_refresh",
        next_run_time=datetime.now() + timedelta(seconds=30),  # first run soon after boot, not immediately
    )
    _scheduler.start()
    logger.info("Research Agent scheduler started (every %sh)", interval_hours)
    return _scheduler


def stop_scheduler():
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
