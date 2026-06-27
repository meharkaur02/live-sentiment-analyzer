FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir kafka-python requests python-dotenv tweepy newsapi-python
COPY producer/ producer/
COPY .env.example .env
CMD ["python", "producer/producer.py"]
