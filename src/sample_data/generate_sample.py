"""Generate synthetic sample data to make the pipeline runnable immediately."""
import os, csv, uuid, random, datetime as dt, json, pathlib

BASE = pathlib.Path("data/input")
BASE.mkdir(parents=True, exist_ok=True)

random.seed(42)

genres = ["pop","rock","hip-hop","edm","country"]
artists = [{"id": str(uuid.uuid4()), "name": n, "genre": random.choice(genres)} for n in [
    "The Comets", "Neon Whisper", "Echo Drive", "Midnight Lullaby", "Circuit Bloom",
    "Glitter Wolves", "Skyline Motel", "Paper Planets", "Velvet Static", "Chrome Prairie"
]]

users = [{"id": str(uuid.uuid4()), "email": f"user{i}@example.com", "signup_ts": (dt.datetime.utcnow()-dt.timedelta(days=random.randint(1,400))).isoformat()} for i in range(400)]

# concerts per artist
concerts = []
for a in artists:
    for _ in range(random.randint(2,6)):
        concerts.append({
            "id": str(uuid.uuid4()),
            "artist_id": a["id"],
            "venue": random.choice(["Grand Hall","Riviera","Orpheum","Pioneer Field","Union Dome"]),
            "city": random.choice(["New York","Austin","Chicago","Seattle","Denver","Nashville"]),
            "date": (dt.datetime.utcnow()+dt.timedelta(days=random.randint(-120,120))).date().isoformat(),
            "ticket_price_usd": random.choice([49,69,89,119,149])
        })

channels = ["view","click","purchase","merch","social","stream"]
actions_map = {
    "view": "view_page",
    "click": "click_cta",
    "purchase": "buy_ticket",
    "merch": "buy_merch",
    "social": "post",
    "stream": "listen",
}

def rand_ts():
    return (dt.datetime.utcnow()-dt.timedelta(days=random.randint(0,180), hours=random.randint(0,23), minutes=random.randint(0,59))).isoformat()

interactions = []
for u in users:
    # choose 1-3 favorite artists to bias events toward
    favs = random.sample(artists, k=random.randint(1,3))
    for _ in range(random.randint(5,30)):
        a = random.choice(favs if random.random()<0.7 else artists)
        ch = random.choices(channels, weights=[45,25,6,5,8,11], k=1)[0]
        cands = [c for c in concerts if c["artist_id"]==a["id"]]
        c = random.choice(cands) if cands else None
        meta = {}
        if ch=="purchase" and c:
            meta = {"ticket_price_usd": c["ticket_price_usd"], "concert_city": c["city"]}
        if ch=="merch" and random.random()<0.8:
            meta = {"sku": random.choice(["tee","hoodie","vinyl","poster"]), "amount": random.choice([25,35,50])}
        if ch=="social":
            meta = {"platform": random.choice(["x","instagram","tiktok"]), "likes": random.randint(0,100)}
        if ch=="stream":
            meta = {"platform": random.choice(["spotify","apple_music","ytm"]), "minutes": random.randint(1,60)}
        interactions.append({
            "id": str(uuid.uuid4()),
            "user_id": u["id"],
            "artist_id": a["id"],
            "concert_id": c["id"] if c else None,
            "channel": ch,
            "action": actions_map[ch],
            "ts": rand_ts(),
            "meta_json": meta
        })

def write_json(path, records):
    with open(BASE / path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r)+"\n")  # NDJSON

write_json("artists.jsonl", artists)
write_json("users.jsonl", users)
write_json("concerts.jsonl", concerts)
write_json("interactions.jsonl", interactions)

print(f"Wrote sample data to {BASE}")
