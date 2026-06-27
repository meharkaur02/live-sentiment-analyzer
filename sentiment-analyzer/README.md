# 📡 Live Sentiment Analyzer

> Real-time sentiment analysis pipeline built with **Kafka**, **HuggingFace RoBERTa**, **SQLite**, and **Streamlit**.  
> Tracks live sentiment across custom keywords from News and Twitter sources.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Kafka](https://img.shields.io/badge/Kafka-Streaming-orange)
![HuggingFace](https://img.shields.io/badge/HuggingFace-RoBERTa-yellow)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)

---

## 🏗️ Architecture

```
NewsAPI / Twitter
       │
       ▼
  Kafka Producer  ──►  Kafka Topic (live-sentiment)
                               │
                               ▼
                        Kafka Consumer
                               │
                    HuggingFace RoBERTa Model
                    (cardiffnlp/twitter-roberta)
                               │
                               ▼
                          SQLite DB
                               │
                               ▼
                    Streamlit Live Dashboard
                    ┌────────────────────┐
                    │ KPIs  │  Pie chart │
                    │ Timeline           │
                    │ By Keyword Bar     │
                    │ Word Clouds        │
                    │ Live Feed          │
                    └────────────────────┘
```

---

## 🚀 Quick Start (3 options)

### Option 1: Demo Mode (no API keys needed)
```bash
git clone <your-repo>
cd sentiment-analyzer
pip install -r requirements.txt
python demo_mode.py
# Open http://localhost:8501
```

### Option 2: Full Local (real data, needs API keys)
```bash
cp .env.example .env
# Edit .env and add your API keys

# Start Kafka (Docker required only for Kafka)
docker-compose up zookeeper kafka -d

# Run the pipeline
bash run_local.sh
```

### Option 3: Full Docker
```bash
cp .env.example .env
# Edit .env and add your API keys
docker-compose up --build
# Open http://localhost:8501
```

---

## 🔑 Getting API Keys (Free)

| Service | URL | Free Tier |
|---------|-----|-----------|
| NewsAPI | https://newsapi.org/register | 100 req/day |
| Twitter API v2 | https://developer.twitter.com | 500k tweets/month |

---

## 📁 Project Structure

```
sentiment-analyzer/
├── producer/
│   ├── producer.py        # Fetches data → Kafka
│   └── Dockerfile
├── consumer/
│   ├── consumer.py        # Kafka → ML model → DB
│   └── Dockerfile
├── dashboard/
│   ├── app.py             # Streamlit live dashboard
│   └── Dockerfile
├── models/
│   └── sentiment_model.py # HuggingFace RoBERTa wrapper
├── db/
│   └── database.py        # SQLite helper functions
├── demo_mode.py           # Run without Kafka/API keys
├── run_local.sh           # One-command local runner
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## 🤖 Model

Using `cardiffnlp/twitter-roberta-base-sentiment-latest`:
- Trained on **~124M tweets**
- 3 classes: **positive**, **neutral**, **negative**
- Better than VADER for social media text (understands context, slang, negation)
- ~125MB model download on first run

---

## 📊 Dashboard Features

| Feature | Description |
|---------|-------------|
| KPI Cards | Total analyzed, % positive, % negative, avg confidence |
| Sentiment Pie | Overall distribution donut chart |
| Timeline | Volume by sentiment label over time |
| Keyword Bar | Compare sentiment across tracked topics |
| Word Clouds | Top words in positive vs negative messages |
| Live Feed | Real-time stream with labels and confidence |
| Sidebar Filters | Filter by keyword, source, refresh rate |

---

## 💡 Interview Talking Points

- **Why Kafka?** Decouples ingestion from inference — producer and consumer scale independently
- **Why RoBERTa over VADER?** VADER is lexicon-based; RoBERTa understands context, negation, and sarcasm
- **How to scale to 1M messages/day?** Kafka partitions + multiple consumer instances + model batching
- **How to handle lag?** Kafka consumer group offsets ensure at-least-once delivery; idempotent DB inserts prevent duplicates
- **How to detect model drift?** Monitor confidence score distribution over time — a drop signals distribution shift

---

## 📈 Potential Enhancements

- [ ] Add Tweepy v2 streaming for real-time tweets
- [ ] Alert system (email/Slack) when negative sentiment spikes
- [ ] Named Entity Recognition to auto-detect topics
- [ ] Multi-language support with XLM-RoBERTa
- [ ] Deploy to Hugging Face Spaces (free hosting)

---

## 🛠️ Tech Stack

| Layer | Tech |
|-------|------|
| Streaming | Apache Kafka |
| ML Model | HuggingFace Transformers (RoBERTa) |
| Data Sources | NewsAPI, Twitter API v2 |
| Storage | SQLite (swap to PostgreSQL for production) |
| Dashboard | Streamlit + Plotly + WordCloud |
| Containerization | Docker + Docker Compose |
| Language | Python 3.11 |
