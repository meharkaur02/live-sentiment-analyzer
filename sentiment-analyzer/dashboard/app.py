"""
dashboard/app.py
Live Streamlit dashboard — auto-refreshes every 10 seconds.
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import time
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "db/sentiment.db")

st.set_page_config(
    page_title="Live Sentiment Analyzer",
    page_icon="📡",
    layout="wide",
)

SENTIMENT_COLORS = {
    "positive": "#22c55e",
    "neutral":  "#f59e0b",
    "negative": "#ef4444",
}

# ── helpers ────────────────────────────────────────────────────────────────

def load_data(limit: int = 500) -> pd.DataFrame:
    if not os.path.exists(DB_PATH):
        return pd.DataFrame(columns=["id","text","source","keyword","label","score","timestamp"])
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(
        f"SELECT * FROM sentiment_results ORDER BY timestamp DESC LIMIT {limit}",
        conn, parse_dates=["timestamp"]
    )
    conn.close()
    return df


def kpi_cards(df: pd.DataFrame):
    total   = len(df)
    pos_pct = round(100 * (df["label"] == "positive").sum() / max(total, 1))
    neg_pct = round(100 * (df["label"] == "negative").sum() / max(total, 1))
    avg_conf = round(df["score"].mean() * 100, 1) if total else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Analyzed",    total)
    c2.metric("Positive %",        f"{pos_pct}%")
    c3.metric("Negative %",        f"{neg_pct}%")
    c4.metric("Avg Confidence",    f"{avg_conf}%")


def sentiment_pie(df: pd.DataFrame):
    counts = df["label"].value_counts().reset_index()
    counts.columns = ["label", "count"]
    fig = px.pie(
        counts, values="count", names="label",
        color="label",
        color_discrete_map=SENTIMENT_COLORS,
        hole=0.45,
        title="Overall Sentiment Distribution",
    )
    fig.update_layout(margin=dict(t=40, b=0, l=0, r=0))
    st.plotly_chart(fig, use_container_width=True)


def sentiment_over_time(df: pd.DataFrame):
    if df.empty:
        return
    df2 = df.copy()
    df2["minute"] = df2["timestamp"].dt.floor("1min")
    timeline = (
        df2.groupby(["minute", "label"])
        .size().reset_index(name="count")
    )
    fig = px.line(
        timeline, x="minute", y="count", color="label",
        color_discrete_map=SENTIMENT_COLORS,
        title="Sentiment Volume Over Time",
        labels={"minute": "Time", "count": "Messages"},
    )
    fig.update_layout(margin=dict(t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)


def by_keyword_chart(df: pd.DataFrame):
    if df.empty:
        return
    grouped = df.groupby(["keyword", "label"]).size().reset_index(name="count")
    fig = px.bar(
        grouped, x="keyword", y="count", color="label",
        color_discrete_map=SENTIMENT_COLORS,
        barmode="group",
        title="Sentiment by Keyword",
    )
    fig.update_layout(margin=dict(t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)


def word_cloud(df: pd.DataFrame, label: str):
    sub = df[df["label"] == label]
    if sub.empty:
        st.info(f"No {label} messages yet.")
        return
    text = " ".join(sub["text"].tolist())
    wc = WordCloud(
        width=600, height=300,
        background_color="white",
        colormap="RdYlGn" if label == "positive" else "Reds",
        max_words=80,
    ).generate(text)
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    st.pyplot(fig)
    plt.close(fig)


def latest_feed(df: pd.DataFrame):
    if df.empty:
        st.info("No data yet — waiting for messages…")
        return
    for _, row in df.head(10).iterrows():
        color = SENTIMENT_COLORS.get(row["label"], "#888")
        badge = f'<span style="background:{color};color:#fff;padding:2px 8px;border-radius:4px;font-size:12px">{row["label"].upper()}</span>'
        st.markdown(
            f'{badge} &nbsp;**[{row["source"]} · {row["keyword"]}]** &nbsp;'
            f'<span style="font-size:13px">{row["text"][:140]}</span>',
            unsafe_allow_html=True,
        )
        st.divider()


# ── layout ─────────────────────────────────────────────────────────────────

st.title("📡 Live Sentiment Analyzer")
st.caption("Tracking real-time sentiment from News & Twitter using RoBERTa")

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Controls")
    refresh_rate = st.slider("Refresh every (s)", 5, 60, 10)
    keyword_filter = st.text_input("Filter by keyword", "")
    source_filter  = st.selectbox("Source", ["All", "news", "twitter"])
    st.markdown("---")
    st.markdown("**Data sources**")
    st.markdown("- 📰 NewsAPI\n- 🐦 Twitter (simulated)\n")
    st.markdown("**Model**")
    st.markdown("`cardiffnlp/twitter-roberta-base-sentiment-latest`")

placeholder = st.empty()

while True:
    df = load_data()

    # Apply filters
    if keyword_filter:
        df = df[df["keyword"].str.lower() == keyword_filter.lower()]
    if source_filter != "All":
        df = df[df["source"] == source_filter]

    with placeholder.container():
        kpi_cards(df)
        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            sentiment_pie(df)
        with col2:
            sentiment_over_time(df)

        st.markdown("---")
        by_keyword_chart(df)

        st.markdown("---")
        st.subheader("☁️ Word Clouds")
        wc1, wc2 = st.columns(2)
        with wc1:
            st.markdown("**Positive messages**")
            word_cloud(df, "positive")
        with wc2:
            st.markdown("**Negative messages**")
            word_cloud(df, "negative")

        st.markdown("---")
        st.subheader("📋 Live Feed")
        latest_feed(df)

    time.sleep(refresh_rate)
    st.rerun()
