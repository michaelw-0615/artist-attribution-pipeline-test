import os
import sys

# Ensure project root is on sys.path so `src` can be imported when running
# this file as a top-level script (e.g., `streamlit run src/dashboard/app.py`).
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st
import pandas as pd
from src.utils.db import get_conn

st.set_page_config(page_title="Artist Attribution Dashboard", layout="wide")

st.title("🎵 Artist Attribution Dashboard")
conn = get_conn()

# Top artists by metric
allowed_metrics = ["purchase_count", "ctr", "merch_orders", "stream_lift", "view_count", "click_count", "stream_count"]
metric = st.selectbox("Sort artists by", allowed_metrics)
limit = st.slider("How many artists?", 5, 50, 10)

# Explicitly select columns from artist_metrics to avoid duplicate column names (m.* would include artist_id)
q = (
    "SELECT a.id as artist_id, a.name as artist_name, "
    "m.ctr, m.ticket_sales, m.merch_orders, m.stream_lift, "
    "m.view_count, m.click_count, m.purchase_count, m.stream_count, m.updated_at "
    "FROM artist_metrics m JOIN artists a ON a.id=m.artist_id "
    f"ORDER BY m.{metric} DESC LIMIT ?"
)

try:
    df = pd.read_sql_query(q, conn, params=(limit,))
    st.dataframe(df)
except Exception as e:
    st.error(f"无法加载艺术家指标：{e}")
    st.stop()

# Drilldown
artist_id = st.text_input("Artist ID to inspect (copy from table above)", value=df["artist_id"].iloc[0] if not df.empty else "")
if artist_id:
    # funnel counts
    row = conn.execute("SELECT view_count, click_count, purchase_count, stream_count FROM artist_metrics WHERE artist_id=?", (artist_id,)).fetchone()
    if row:
        st.subheader("Funnel Counts (view → click → purchase → stream)")
        funnel = pd.DataFrame({"stage": ["view","click","purchase","stream"], "count": [row[0], row[1], row[2], row[3]]})
        st.bar_chart(funnel, x="stage", y="count")  # Streamlit uses altair; simple chart
