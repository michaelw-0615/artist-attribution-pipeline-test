"""Load raw CSV/JSON into normalized tables.
Place raw files into data/input and call this module.
"""
import os, json, glob, pandas as pd
import numpy as np
import datetime
from dateutil import parser as dparser
from ..utils.db import get_conn

INPUT_DIR = "data/input"

def _ensure_dirs():
    os.makedirs("data/processed", exist_ok=True)

def load_artists_users_concerts():
    """Load base entities if present (CSV/JSON)."""
    conn = get_conn()
    cur = conn.cursor()

    def _to_sql_value(v):
        """Convert pandas/numpy types to plain Python types that sqlite3 accepts.

        - pd.NA, NaN, None -> None
        - numpy scalar -> native python scalar via .item()
        - datetime/date/datetime -> ISO string
        - bytes/str/int/float left as-is
        - fallback: convert to str
        """
        # handle None-like / NA
        try:
            if pd.isna(v):
                return None
        except Exception:
            pass

        if isinstance(v, (np.generic,)):
            try:
                return v.item()
            except Exception:
                return str(v)

        if isinstance(v, (datetime.datetime, datetime.date)):
            return v.isoformat()

        if isinstance(v, (str, int, float, bytes)):
            return v

        # fallback to string representation
        return str(v)

    # Artists
    for path in glob.glob(os.path.join(INPUT_DIR, "artists.*")):
        df = _read_any(path)
        for _, r in df.iterrows():
            cur.execute("INSERT OR IGNORE INTO artists(id,name,genre) VALUES(?,?,?)",
                        (_to_sql_value(r.get('id')), _to_sql_value(r.get('name')), _to_sql_value(r.get('genre'))))

    # Users
    for path in glob.glob(os.path.join(INPUT_DIR, "users.*")):
        df = _read_any(path)
        for _, r in df.iterrows():
            cur.execute("INSERT OR IGNORE INTO users(id,email,signup_ts) VALUES(?,?,?)",
                        (_to_sql_value(r.get('id')), _to_sql_value(r.get('email')), _to_sql_value(r.get('signup_ts'))))

    # Concerts
    for path in glob.glob(os.path.join(INPUT_DIR, "concerts.*")):
        df = _read_any(path)
        for _, r in df.iterrows():
            cur.execute("INSERT OR IGNORE INTO concerts(id,artist_id,venue,city,date,ticket_price_usd) VALUES(?,?,?,?,?,?)",
                        (_to_sql_value(r.get('id')), _to_sql_value(r.get('artist_id')), _to_sql_value(r.get('venue')),
                         _to_sql_value(r.get('city')), _to_sql_value(r.get('date')), _to_sql_value(r.get('ticket_price_usd'))))

    conn.commit()

def load_interactions():
    """Load interactions from CSV/JSON.

    Expected columns: id,user_id,artist_id,concert_id,channel,action,ts,meta_json
"""
    conn = get_conn()
    cur = conn.cursor()

    for path in glob.glob(os.path.join(INPUT_DIR, "interactions.*")):
        df = _read_any(path)
        for _, r in df.iterrows():
            meta = r.get('meta_json')
            if isinstance(meta, dict):
                meta = json.dumps(meta)
            cur.execute("INSERT OR IGNORE INTO interactions(id,user_id,artist_id,concert_id,channel,action,ts,meta_json) VALUES(?,?,?,?,?,?,?,?)",
                        (r.get('id'), r.get('user_id'), r.get('artist_id'), r.get('concert_id'),
                         r.get('channel'), r.get('action'), r.get('ts'), meta))
    conn.commit()

def _read_any(path):
    if path.endswith(".csv"):
        return pd.read_csv(path)
    elif path.endswith(".json") or path.endswith(".ndjson") or path.endswith(".jsonl"):
        try:
            return pd.read_json(path, lines=True)
        except ValueError:
            return pd.read_json(path)
    else:
        raise ValueError(f"Unsupported file type: {path}")
