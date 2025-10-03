"""
CLI: fetch concerts from Ticketmaster for all artists in DB and write NDJSON
to data/input/concerts.jsonl (method 1 "file drop" ingestion).
"""
import os, json, pathlib
from typing import Dict
from ..utils.db import get_conn
from .ticketmaster import fetch_concerts_for_artist_tm

OUT = pathlib.Path("data/input/concerts.jsonl")
OUT.parent.mkdir(parents=True, exist_ok=True)

def main(country_code: str = "US", size: int = 100):
    # Ensure artists exist (either from sample generator or your own list)
    conn = get_conn()
    rows = conn.execute("SELECT id, name FROM artists").fetchall()
    if not rows:
        raise SystemExit("No artists found. Insert artists first (e.g., run sample generator).")

    # Build mapping: artist_name -> artist_id
    name_to_id: Dict[str, str] = {r["name"]: r["id"] for r in rows}

    # Fetch + write NDJSON
    with open(OUT, "w", encoding="utf-8") as f:
        for r in rows:
            a_id, a_name = r["id"], r["name"]
            concerts = fetch_concerts_for_artist_tm(a_name, country_code=country_code, size=size)
            for c in concerts:
                # replace artist_id via name map
                c["artist_id"] = name_to_id.get(c.get("artist_name"))
                c.pop("artist_name", None)
                f.write(json.dumps(c) + "\n")

    print(f"Wrote {OUT} (NDJSON). Now run: python main.py")

if __name__ == "__main__":
    main()
