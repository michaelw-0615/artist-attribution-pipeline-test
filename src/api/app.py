"""FastAPI app to serve insights."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from ..utils.db import get_conn

app = FastAPI(title="Artist Attribution API", version="1.0.0")


class ArtistMetrics(BaseModel):
    artist_id: str
    ctr: float
    ticket_sales: int
    merch_orders: int
    stream_lift: float
    view_count: int
    click_count: int
    purchase_count: int
    stream_count: int

@app.get("/artists/top")
def top_artists(limit: int = 10, sort_by: str = "purchase_count"):
    if sort_by not in {"ctr","ticket_sales","merch_orders","stream_lift","view_count","click_count","purchase_count","stream_count"}:
        sort_by = "purchase_count"
    conn = get_conn()
    rows = conn.execute(f"SELECT a.id, a.name, m.* FROM artist_metrics m JOIN artists a ON a.id=m.artist_id ORDER BY m.{sort_by} DESC LIMIT ?", (limit,)).fetchall()
    return [{"artist_id": r[0], "artist_name": r[1], "metrics": {
        "ctr": r[3], "ticket_sales": r[4], "merch_orders": r[5], "stream_lift": r[6],
        "view_count": r[7], "click_count": r[8], "purchase_count": r[9], "stream_count": r[10]
    }} for r in rows]

@app.get("/artists/{artist_id}/metrics", response_model=ArtistMetrics)
def artist_metrics(artist_id: str):
    conn = get_conn()
    r = conn.execute("SELECT * FROM artist_metrics WHERE artist_id=?", (artist_id,)).fetchone()
    if not r:
        raise HTTPException(status_code=404, detail="No metrics for artist")
    return ArtistMetrics(
        artist_id=r[0], ctr=r[1] or 0.0, ticket_sales=r[2] or 0, merch_orders=r[3] or 0,
        stream_lift=r[4] or 0.0, view_count=r[5] or 0, click_count=r[6] or 0,
        purchase_count=r[7] or 0, stream_count=r[8] or 0
    )

@app.get("/users/{user_id}/attribution")
def user_attribution(user_id: str):
    conn = get_conn()
    rows = conn.execute("SELECT u.user_id, u.artist_id, u.score, u.primary_flag, a.name FROM user_artist_scores u JOIN artists a ON a.id=u.artist_id WHERE u.user_id=? ORDER BY score DESC", (user_id,)).fetchall()
    return [{"user_id": r[0], "artist_id": r[1], "artist_name": r[4], "score": r[2], "primary": bool(r[3])} for r in rows]
