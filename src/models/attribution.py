"""Attribution engine: multi-touch time-decay with channel weights.
- Score(interaction) = channel_weight * decay_factor(delta_days; half_life_days)
- Aggregate per (user_id, artist_id)
- Primary artist = argmax score per user
"""
import math, json
from collections import defaultdict
from datetime import datetime, timezone
from dateutil import parser as dparser
from ..utils.db import get_conn

CHANNEL_WEIGHTS = {
    "view": 0.2,
    "click": 0.6,
    "purchase": 3.0,     # ticket purchase
    "merch": 2.0,        # merch purchase
    "social": 0.8,
    "stream": 0.4,
}

HALF_LIFE_DAYS = 30.0  # configurable half-life

def _decay_factor(days):
    return 0.5 ** (days / HALF_LIFE_DAYS)

def _days_between(ts_str, ref):
    ts = dparser.parse(ts_str)
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    delta = ref - ts
    return max(delta.days + delta.seconds/86400.0, 0.0)

def run_attribution():
    conn = get_conn()
    cur = conn.cursor()

    # fetch all interactions
    rows = cur.execute("SELECT user_id, artist_id, channel, ts FROM interactions").fetchall()
    ref = datetime.now(timezone.utc)

    scores = defaultdict(lambda: defaultdict(float))
    last_touch = defaultdict(lambda: defaultdict(str))

    for r in rows:
        ch = r[2]
        w = CHANNEL_WEIGHTS.get(ch, 0.3)
        days = _days_between(r[3], ref)
        score = w * _decay_factor(days)
        scores[r[0]][r[1]] += score
        # update last touch
        if not last_touch[r[0]][r[1]] or dparser.parse(r[3]) > dparser.parse(last_touch[r[0]][r[1]]):
            last_touch[r[0]][r[1]] = r[3]

    # write to user_artist_scores
    cur.execute("DELETE FROM user_artist_scores")
    for user_id, m in scores.items():
        # find primary
        primary_artist = max(m.items(), key=lambda kv: kv[1])[0] if m else None
        for artist_id, sc in m.items():
            cur.execute(
                "INSERT OR REPLACE INTO user_artist_scores(user_id,artist_id,score,last_touch_ts,primary_flag) VALUES(?,?,?,?,?)",
                (user_id, artist_id, sc, last_touch[user_id][artist_id], 1 if artist_id == primary_artist else 0)
            )
    conn.commit()
