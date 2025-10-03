PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS artists (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  genre TEXT
);

CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE,
  signup_ts TEXT
);

CREATE TABLE IF NOT EXISTS concerts (
  id TEXT PRIMARY KEY,
  artist_id TEXT NOT NULL REFERENCES artists(id),
  venue TEXT,
  city TEXT,
  date TEXT,
  ticket_price_usd REAL
);

-- channel: view|click|purchase|merch|social|stream
-- action: generic action label (e.g., 'view_page','click_cta','buy_ticket','buy_merch','post','listen')
CREATE TABLE IF NOT EXISTS interactions (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  artist_id TEXT NOT NULL REFERENCES artists(id),
  concert_id TEXT REFERENCES concerts(id),
  channel TEXT NOT NULL,
  action TEXT NOT NULL,
  ts TEXT NOT NULL,
  meta_json TEXT
);

CREATE INDEX IF NOT EXISTS idx_interactions_user_ts ON interactions(user_id, ts);
CREATE INDEX IF NOT EXISTS idx_interactions_artist_ts ON interactions(artist_id, ts);

CREATE TABLE IF NOT EXISTS user_artist_scores (
  user_id TEXT NOT NULL REFERENCES users(id),
  artist_id TEXT NOT NULL REFERENCES artists(id),
  score REAL NOT NULL,
  last_touch_ts TEXT,
  primary_flag INTEGER DEFAULT 0,
  PRIMARY KEY (user_id, artist_id)
);

CREATE TABLE IF NOT EXISTS artist_metrics (
  artist_id TEXT PRIMARY KEY REFERENCES artists(id),
  ctr REAL,
  ticket_sales INTEGER,
  merch_orders INTEGER,
  stream_lift REAL,
  view_count INTEGER,
  click_count INTEGER,
  purchase_count INTEGER,
  stream_count INTEGER,
  updated_at TEXT
);
