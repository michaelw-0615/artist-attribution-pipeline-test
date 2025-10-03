import os, uuid, requests, time, json, hashlib, pathlib, random
from typing import List, Dict

TM_API = "https://app.ticketmaster.com/discovery/v2/events.json"
TM_KEY = os.environ["TICKETMASTER_API_KEY"]  # must be set

# Rate-limit config
MAX_RPS = float(os.environ.get("TM_MAX_RPS", "4.5"))  # below 5 to be safe
MIN_DELAY = 1.0 / MAX_RPS  # seconds between calls

# Backoff config
MAX_RETRIES = int(os.environ.get("TM_MAX_RETRIES", "5"))
BASE_BACKOFF = float(os.environ.get("TM_BASE_BACKOFF", "1.0"))  # seconds
MAX_BACKOFF = float(os.environ.get("TM_MAX_BACKOFF", "30.0"))

# Simple on-disk cache
CACHE_DIR = pathlib.Path("data/cache/ticketmaster")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

_last_call_ts = 0.0

def _throttle():
    """Respect per-second cap."""
    global _last_call_ts
    now = time.time()
    elapsed = now - _last_call_ts
    sleep_s = max(0.0, MIN_DELAY - elapsed)
    if sleep_s > 0:
        time.sleep(sleep_s + random.uniform(0, 0.05))  # tiny jitter
    _last_call_ts = time.time()

def _cache_key(params: Dict) -> pathlib.Path:
    s = json.dumps(params, sort_keys=True)
    h = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{h}.json"

def _fetch_with_retries(params: Dict) -> Dict:
    """GET with throttle, cache, 429-aware backoff, and jitter."""
    # Check cache first
    ck = _cache_key(params)
    if ck.exists():
        with open(ck, "r", encoding="utf-8") as f:
            return json.load(f)

    # Not cached → hit API with retries
    backoff = BASE_BACKOFF
    for attempt in range(1, MAX_RETRIES + 1):
        _throttle()
        try:
            r = requests.get(TM_API, params=params, timeout=20)
            if r.status_code == 429:
                # Honor Retry-After if provided
                ra = r.headers.get("Retry-After")
                wait = float(ra) if ra else backoff + random.uniform(0, 0.5)
                time.sleep(min(wait, MAX_BACKOFF))
                backoff = min(backoff * 2, MAX_BACKOFF)
                continue
            r.raise_for_status()
            data = r.json()
            # write to cache
            with open(ck, "w", encoding="utf-8") as f:
                json.dump(data, f)
            return data
        except requests.HTTPError as e:
            # For 5xx, backoff and retry; for 4xx (not 429), re-raise
            status = getattr(e.response, "status_code", None)
            if status and 500 <= status < 600:
                time.sleep(min(backoff + random.uniform(0, 0.5), MAX_BACKOFF))
                backoff = min(backoff * 2, MAX_BACKOFF)
                continue
            raise
        except requests.RequestException:
            # network issue → backoff & retry
            time.sleep(min(backoff + random.uniform(0, 0.5), MAX_BACKOFF))
            backoff = min(backoff * 2, MAX_BACKOFF)

    raise RuntimeError("Max retries exceeded for Ticketmaster API.")

def fetch_concerts_for_artist_tm(artist_name: str, country_code: str = "US", size: int = 100) -> List[Dict]:
    """
    Returns a list of normalized concert dicts for a given artist_name.
    NOTE: artist_id is not known here; we fill it later by name lookup in the CLI.
    """
    params = {
        "apikey": TM_KEY,
        "keyword": artist_name,
        "countryCode": country_code,
        "size": size
    }

    data = _fetch_with_retries(params)
    events = (data.get("_embedded") or {}).get("events") or []
    concerts = []
    for ev in events:
        start = (ev.get("dates") or {}).get("start") or {}
        local_date = start.get("localDate") or start.get("dateTime")
        venues = (ev.get("_embedded") or {}).get("venues") or [{}]
        v0 = venues[0] if venues else {}
        venue_name = v0.get("name") or ""
        city_name = (v0.get("city") or {}).get("name") or ""
        concerts.append({
            "id": str(uuid.uuid4()),
            "artist_id": None,            # mapped later
            "artist_name": artist_name,   # carried for mapping
            "venue": venue_name,
            "city": city_name,
            "date": local_date,
            "ticket_price_usd": None
        })
    return concerts
