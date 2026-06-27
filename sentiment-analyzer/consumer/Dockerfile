FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir kafka-python transformers torch --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir python-dotenv sqlalchemy
COPY consumer/ consumer/
COPY models/ models/
COPY db/ db/
COPY .env.example .env
CMD ["python", "consumer/consumer.py"]
