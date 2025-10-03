# Artist Attribution Pipeline (Concerts/Ticketing → Multi‑Touch Attribution)

This is self-contained project that ingests (or scrapes) concert/ticketing and engagement events from Ticketmaster API, stitches user touchpoints, attributes users to artists with scores, and surfaces conversion funnels (view → click → purchase → stream) via both a REST API (FastAPI) and a dashboard (Streamlit).

## Features
- **Clean schema** for `artists`, `users`, `concerts`, `interactions` (SQLite by default).
- **ETL pipeline**: ingest CSV/JSON (or scraping stubs), transform, and load.
- **Attribution**: multi-touch time-decay with channel weights (views, clicks, purchases, merch, social, streams).
- **Metrics**: CTR, ticket sales, merch orders, stream lift; per-artist funnels.
- **API**: FastAPI endpoints for insights.
- **Dashboard**: Streamlit to visualize top artists & funnels.
- **Bonus**: Channel-level conversion attribution across touchpoints.

## Quickstart
```bash
# 1) Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2a) Install dependencies
pip install -r requirements.txt

# 2b) (Optional) Send a valid Ticketmaster API key to environment variables
export TICKETMASTER_API_KEY=<your_api_key>

# 3) Generate sample data (optional), fetch data from Ticketmaster (optional) and run the pipeline
python src/sample_data/generate_sample.py
python -m src.ingest.ingest_ticketmaster_cli
python main.py  # builds DB, ingests data, computes attribution & metrics

# 4a) Run API (FastAPI + Uvicorn)
uvicorn src.api.app:app --reload --port 8000

# 4b) Run Dashboard (Streamlit)
streamlit run src/dashboard/app.py
```

Open:
- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

## Project Structure
```
artist_attribution_pipeline/
├── README.md
├── requirements.txt
├── main.py
├── Makefile
├── db/
│   ├── schema.sql
│   └── seed.sql
├── data/
│   ├── input/         # place raw CSV/JSON or scraping outputs here
│   └── processed/     # normalized outputs
├── src/
│   ├── utils/
│   │   └── db.py
│   ├── ingest/
│   │   ├── loader.py
│   │   └── scraper_stub.py
│   ├── transform/
│   │   └── normalize.py
│   ├── models/
│   │   └── attribution.py
│   ├── metrics/
│   │   └── compute_metrics.py
│   ├── api/
│   │   └── app.py
│   ├── dashboard/
│   │   └── app.py
│   └── sample_data/
│       └── generate_sample.py
└── tests/
    └── test_smoke.py
```

## Data Model (SQLite)
- **artists**: (id, name, genre)
- **users**: (id, email, signup_ts)
- **concerts**: (id, artist_id, venue, city, date, ticket_price_usd)
- **interactions**: (id, user_id, artist_id, channel, action, ts, concert_id, meta_json)
- **user_artist_scores**: (user_id, artist_id, score, last_touch_ts, primary_flag)
- **artist_metrics**: (artist_id, ctr, ticket_sales, merch_orders, stream_lift, view_count, click_count, purchase_count, stream_count, updated_at)

## Attribution Logic (high level)
1. Score each interaction by **channel weight** × **time-decay** (half-life configurable).
2. Aggregate by `(user_id, artist_id)`.
3. **Primary artist** per user = highest score; others retained as fractional attribution.
4. Compute **funnels** (view→click→purchase→stream) and per-artist KPIs.

## Deployment Notes
- Local: SQLite is default; swap to Postgres by updating `DATABASE_URL` env.
- Containerize: Add Docker (not included by default to keep it minimal).
- Airflow/Prefect: You can schedule `main.py` or port ETL to your orchestrator.

## License
MIT
