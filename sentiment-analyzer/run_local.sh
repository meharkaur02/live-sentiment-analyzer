#!/usr/bin/env bash
# run_local.sh — runs the full pipeline locally (no Docker needed)
# Prerequisites: Python 3.10+, pip, and a running Kafka on localhost:9092
# If you don't have Kafka, run: docker-compose up zookeeper kafka -d

set -e
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Live Sentiment Analyzer — Local Runner"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Install deps
pip install -q -r requirements.txt

# 2. Copy .env if not present
[ ! -f .env ] && cp .env.example .env && echo "Created .env — add your API keys!"

# 3. Start producer in background
echo "[1/3] Starting producer…"
python producer/producer.py &
PRODUCER_PID=$!

# 4. Start consumer in background
echo "[2/3] Starting consumer…"
python consumer/consumer.py &
CONSUMER_PID=$!

# 5. Launch dashboard
echo "[3/3] Starting Streamlit dashboard → http://localhost:8501"
streamlit run dashboard/app.py --server.port=8501

# Cleanup on exit
trap "kill $PRODUCER_PID $CONSUMER_PID 2>/dev/null" EXIT
