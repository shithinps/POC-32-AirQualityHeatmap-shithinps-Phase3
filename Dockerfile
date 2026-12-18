FROM python:3.11-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["sh", "-c", "if [ ! -f data/air_quality_stations.json ]; then python fetch_air_quality.py; fi && exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
