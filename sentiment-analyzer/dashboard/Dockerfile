FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir streamlit plotly wordcloud matplotlib pandas python-dotenv
COPY dashboard/ dashboard/
COPY db/ db/
COPY .env.example .env
EXPOSE 8501
CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
