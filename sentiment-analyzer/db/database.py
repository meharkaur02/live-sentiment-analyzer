import sqlite3
import os
from datetime import datetime

DB_PATH = os.getenv("DB_PATH", "db/sentiment.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiment_results (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            text        TEXT NOT NULL,
            source      TEXT NOT NULL,          -- 'twitter' | 'news'
            keyword     TEXT NOT NULL,
            label       TEXT NOT NULL,          -- 'positive' | 'neutral' | 'negative'
            score       REAL NOT NULL,          -- confidence 0-1
            timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print("[DB] Initialized sentiment_results table.")

def insert_result(text: str, source: str, keyword: str, label: str, score: float):
    conn = get_connection()
    conn.execute(
        "INSERT INTO sentiment_results (text, source, keyword, label, score) VALUES (?, ?, ?, ?, ?)",
        (text[:500], source, keyword, label, round(score, 4))
    )
    conn.commit()
    conn.close()

def fetch_recent(limit: int = 200):
    conn = get_connection()
    df_rows = conn.execute(
        "SELECT * FROM sentiment_results ORDER BY timestamp DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return df_rows

def fetch_summary():
    conn = get_connection()
    rows = conn.execute("""
        SELECT keyword, label, COUNT(*) as count
        FROM sentiment_results
        GROUP BY keyword, label
    """).fetchall()
    conn.close()
    return rows
