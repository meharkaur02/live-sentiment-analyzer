"""
demo_mode.py
Runs the FULL pipeline locally without Kafka or API keys.
Perfect for testing, demos, and portfolio presentations.

Usage: python demo_mode.py
Then open: http://localhost:8501
"""

import os
import sys
import time
import random
import threading
import subprocess
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
os.environ["DB_PATH"] = "db/sentiment.db"

# ── seed the DB with realistic fake data ───────────────────────────────────

MOCK_DATA = {
    "AI": [
        ("AI is transforming healthcare, education and finance at an incredible pace!", "positive"),
        ("Worried about job losses due to AI automation. Very concerning trend.", "negative"),
        ("AI researchers published a new paper on large language models today.", "neutral"),
        ("This new AI tool is absolutely amazing, saves me hours every day!", "positive"),
        ("AI bias in hiring tools is a serious ethical problem we must address.", "negative"),
        ("AI conference scheduled for next month in San Francisco.", "neutral"),
    ],
    "Python": [
        ("Python 3.13 just dropped and the performance improvements are insane!", "positive"),
        ("Python is too slow for production systems. GIL is still a problem.", "negative"),
        ("Updated the Python tutorial for beginners, covers lists and dicts.", "neutral"),
        ("Love how readable Python code is compared to other languages!", "positive"),
        ("Python packaging is a mess. pip, conda, poetry — which one to use?", "negative"),
    ],
    "DataScience": [
        ("Data science is the best career of the decade, amazing salaries!", "positive"),
        ("Tired of cleaning data all day. 80% of DS is just pandas wrangling.", "negative"),
        ("Published a new notebook on kaggle — customer churn prediction.", "neutral"),
        ("Data science skills are in huge demand across every industry!", "positive"),
        ("Another overhyped data science startup just collapsed. Not surprised.", "negative"),
    ],
}


def seed_database():
    from db.database import init_db, insert_result
    init_db()

    print("[Demo] Seeding database with sample data…")
    for keyword, items in MOCK_DATA.items():
        for text, label in items:
            score = round(random.uniform(0.72, 0.99), 4)
            source = random.choice(["news", "twitter"])
            insert_result(text, source, keyword, label, score)
            time.sleep(0.05)
    print(f"[Demo] Seeded {sum(len(v) for v in MOCK_DATA.values())} records.")


def live_stream():
    """Continuously add new fake records to simulate real-time streaming."""
    from db.database import insert_result

    sources = ["news", "twitter"]
    keywords = list(MOCK_DATA.keys())

    print("[Demo] Starting live stream simulation…")
    while True:
        keyword = random.choice(keywords)
        text, label = random.choice(MOCK_DATA[keyword])
        # add slight variation
        text = text + f" [{datetime.utcnow().strftime('%H:%M:%S')}]"
        score = round(random.uniform(0.65, 0.99), 4)
        source = random.choice(sources)
        insert_result(text, source, keyword, label, score)
        print(f"[Stream] {source}/{keyword}: {label.upper()} → {text[:60]}")
        time.sleep(random.uniform(3, 8))


if __name__ == "__main__":
    seed_database()

    # Start background streaming thread
    t = threading.Thread(target=live_stream, daemon=True)
    t.start()

    # Launch Streamlit dashboard
    print("\n[Demo] Launching dashboard → http://localhost:8501\n")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "dashboard/app.py",
        "--server.port=8501",
        "--server.address=localhost",
    ])
