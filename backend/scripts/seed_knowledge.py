"""
One-time (or scheduled) script: refreshes the Eskom/NERSA/Open-Meteo sample
data and embeds it into the Knowledge Agent's pgvector store, so
POST /recommendations can retrieve real evidence instead of only citing a
household's own usage history.

Run from the backend/ directory:
    python -m scripts.seed_knowledge
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.agents import research_agent


def main():
    db = SessionLocal()
    try:
        print("Refreshing data sources...")
        print(research_agent.refresh_all_sources(db))

        print("Embedding rows into the Knowledge Agent...")
        print(research_agent.embed_ingested_sources(db))
    finally:
        db.close()

    print("Done. Re-run this periodically (or via a scheduled job) to keep evidence current.")


if __name__ == "__main__":
    main()
