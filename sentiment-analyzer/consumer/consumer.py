"""
consumer/consumer.py
Reads messages from Kafka, runs the HuggingFace sentiment model,
and writes results to SQLite.
"""

import os
import json
import time
import logging
import sys

# Add project root to path so we can import db and models
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kafka import KafkaConsumer
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [CONSUMER] %(message)s")
log = logging.getLogger(__name__)

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC  = os.getenv("KAFKA_TOPIC", "live-sentiment")


def create_consumer(retries: int = 15) -> KafkaConsumer:
    for i in range(retries):
        try:
            c = KafkaConsumer(
                KAFKA_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                value_deserializer=lambda v: json.loads(v.decode("utf-8")),
                auto_offset_reset="latest",
                group_id="sentiment-group",
            )
            log.info("Connected to Kafka at %s — topic: %s", KAFKA_BROKER, KAFKA_TOPIC)
            return c
        except Exception as e:
            log.warning("Kafka not ready (%s). Retry %d/%d in 5s…", e, i + 1, retries)
            time.sleep(5)
    raise RuntimeError("Could not connect to Kafka after retries.")


def run():
    # Lazy imports so model loads once consumer is ready
    from db.database import init_db, insert_result
    from models.sentiment_model import predict

    init_db()
    consumer = create_consumer()
    log.info("Waiting for messages…")

    for message in consumer:
        data = message.value
        text    = data.get("text", "")
        source  = data.get("source", "unknown")
        keyword = data.get("keyword", "")

        if not text:
            continue

        result = predict(text)
        label  = result["label"]
        score  = result["score"]

        insert_result(text, source, keyword, label, score)
        log.info("[%s|%s] %-10s (%.2f) → %s", source, keyword, label.upper(), score, text[:60])


if __name__ == "__main__":
    run()
