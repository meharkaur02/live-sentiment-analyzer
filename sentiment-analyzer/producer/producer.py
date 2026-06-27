"""
producer/producer.py
Fetches live data from NewsAPI (and optionally Twitter) and pushes
each article/tweet as a JSON message to the Kafka topic.
"""

import os
import json
import time
import logging
from datetime import datetime
from kafka import KafkaProducer
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [PRODUCER] %(message)s")
log = logging.getLogger(__name__)

KAFKA_BROKER  = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC   = os.getenv("KAFKA_TOPIC", "live-sentiment")
NEWS_API_KEY  = os.getenv("NEWS_API_KEY", "")
KEYWORDS      = [k.strip() for k in os.getenv("TRACK_KEYWORDS", "AI,Python,DataScience").split(",")]
POLL_INTERVAL = 60  # seconds between NewsAPI polls


def create_producer(retries: int = 10) -> KafkaProducer:
    for i in range(retries):
        try:
            p = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            )
            log.info("Connected to Kafka at %s", KAFKA_BROKER)
            return p
        except Exception as e:
            log.warning("Kafka not ready (%s). Retry %d/%d in 5s…", e, i + 1, retries)
            time.sleep(5)
    raise RuntimeError("Could not connect to Kafka after retries.")


def fetch_news(keyword: str) -> list[dict]:
    """Fetch top headlines mentioning keyword from NewsAPI."""
    if not NEWS_API_KEY:
        log.warning("NEWS_API_KEY not set — skipping news fetch.")
        return []
    url = (
        f"https://newsapi.org/v2/everything"
        f"?q={keyword}&language=en&sortBy=publishedAt&pageSize=5"
        f"&apiKey={NEWS_API_KEY}"
    )
    try:
        resp = requests.get(url, timeout=10)
        articles = resp.json().get("articles", [])
        results = []
        for a in articles:
            text = (a.get("title") or "") + " " + (a.get("description") or "")
            text = text.strip()
            if len(text) > 20:
                results.append({
                    "text":    text,
                    "source":  "news",
                    "keyword": keyword,
                    "ts":      datetime.utcnow().isoformat(),
                })
        return results
    except Exception as e:
        log.error("NewsAPI error: %s", e)
        return []


def fetch_mock_tweets(keyword: str) -> list[dict]:
    """
    Returns simulated tweet-like messages when Twitter API is not configured.
    Replace this function body with real Tweepy streaming if you have creds.
    """
    import random
    templates = [
        f"I absolutely love {keyword}! Best thing ever.",
        f"{keyword} is really disappointing lately, not sure what happened.",
        f"Just read an interesting article about {keyword}. Quite informative.",
        f"Can't stand {keyword} anymore. Overrated.",
        f"{keyword} is changing the world in amazing ways!",
        f"Meh, {keyword} is okay I guess. Nothing special.",
    ]
    chosen = random.sample(templates, k=min(3, len(templates)))
    return [
        {"text": t, "source": "twitter", "keyword": keyword, "ts": datetime.utcnow().isoformat()}
        for t in chosen
    ]


def run():
    producer = create_producer()
    log.info("Tracking keywords: %s", KEYWORDS)

    while True:
        for keyword in KEYWORDS:
            messages = fetch_news(keyword) + fetch_mock_tweets(keyword)
            for msg in messages:
                producer.send(KAFKA_TOPIC, value=msg)
                log.info("[%s] Sent: %s", msg["source"], msg["text"][:80])
        producer.flush()
        log.info("Sleeping %ds before next poll…", POLL_INTERVAL)
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    run()
