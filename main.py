"""Orchestrator to run the full local pipeline."""
import os
from src.utils.db import run_schema
from src.ingest.loader import load_artists_users_concerts, load_interactions
from src.transform.normalize import normalize_all
from src.models.attribution import run_attribution
from src.metrics.compute_metrics import compute_metrics

def main():
    print("[1/5] Creating schema...")
    run_schema()

    print("[2/5] Loading base entities...")
    load_artists_users_concerts()

    print("[3/5] Loading interactions & normalize...")
    load_interactions()
    normalize_all()

    print("[4/5] Running attribution...")
    run_attribution()

    print("[5/5] Computing metrics...")
    compute_metrics()

    print("Done. SQLite DB at 'attribution.db'\nRun API: uvicorn src.api.app:app --reload --port 8000\nRun Dashboard: streamlit run src.dashboard.app.py")

if __name__ == "__main__":
    main()
