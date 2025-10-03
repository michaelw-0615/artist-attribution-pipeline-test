"""Compute per-artist metrics:
- CTR = clicks / views
- ticket_sales = count of purchase actions
- merch_orders = count of merch actions
- stream_lift = streams from attributed primary users / streams from non-primary users (simple proxy)
- funnel counts: views, clicks, purchases, streams
"""
from collections import defaultdict
from ..utils.db import get_conn

def compute_metrics():
    conn = get_conn()
    cur = conn.cursor()

    # Gather raw counts by artist
    rows = cur.execute("SELECT artist_id, channel FROM interactions").fetchall()
    counts = defaultdict(lambda: defaultdict(int))
    for a_id, ch in rows:
        counts[a_id][ch] += 1

    # CTR
    artist_ids = [r[0] for r in cur.execute("SELECT id FROM artists").fetchall()]
    for a in artist_ids:
        views = counts[a].get("view", 0)
        clicks = counts[a].get("click", 0)
        purchases = counts[a].get("purchase", 0)
        merchs = counts[a].get("merch", 0)
        streams = counts[a].get("stream", 0)

        ctr = (clicks / views) if views > 0 else 0.0

        # stream lift proxy: streams by primary-attributed users vs others
        primary_user_ids = [r[0] for r in cur.execute(
            "SELECT user_id FROM user_artist_scores WHERE artist_id=? AND primary_flag=1", (a,)).fetchall()]
        if primary_user_ids:
            q1 = cur.execute("SELECT COUNT(*) FROM interactions WHERE artist_id=? AND channel='stream' AND user_id IN (%s)"
                             % ("?"+",?"*(len(primary_user_ids)-1)), [a, *primary_user_ids]).fetchone()[0]
            q2 = cur.execute("SELECT COUNT(*) FROM interactions WHERE artist_id=? AND channel='stream' AND user_id NOT IN (%s)"
                             % ("?"+",?"*(len(primary_user_ids)-1)), [a, *primary_user_ids]).fetchone()[0]
            stream_lift = (q1 / max(q2,1))
        else:
            stream_lift = 0.0

        cur.execute("""INSERT OR REPLACE INTO artist_metrics
                       (artist_id, ctr, ticket_sales, merch_orders, stream_lift, view_count, click_count, purchase_count, stream_count, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""", 
                    (a, ctr, purchases, merchs, stream_lift, views, clicks, purchases, streams))

    conn.commit()
