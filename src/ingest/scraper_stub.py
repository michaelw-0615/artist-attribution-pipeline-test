"""Scraper stub to illustrate how you could ingest from the web.
This does NOT actually scrape (to keep the project runnable offline).
Replace `fetch_*` functions with real scrapers or API calls (Ticketmaster, Shopify, X, Spotify, etc.).
"""
import random, uuid, datetime as dt

def fetch_concerts_for_artist(artist_id: str):
    # TODO: Replace with real scraping/API logic.
    today = dt.datetime.utcnow().date()
    return [{
        "id": str(uuid.uuid4()),
        "artist_id": artist_id,
        "venue": "Sample Arena",
        "city": "New York",
        "date": str(today + dt.timedelta(days=random.randint(1,120))),
        "ticket_price_usd": random.choice([49, 79, 99, 129])
    }]

def fetch_social_posts(artist_id: str, user_id: str):
    # TODO: Replace with real scraping/API logic.
    return [{
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "artist_id": artist_id,
        "channel": "social",
        "action": "post",
        "ts": dt.datetime.utcnow().isoformat(),
        "meta_json": {"platform": "x", "likes": random.randint(0,50)}
    }]
