FROM python:3.11-slim

WORKDIR /app

# Install system deps for FastAPI + LINE SDK
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY main.py .
COPY gpt_handler.py .
COPY photo_handler.py .
COPY rich_menu.py .
COPY firestore_client.py .
COPY -r liff_app ./liff_app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s \
    CMD curl -f http://localhost:8000/ || exit 1

# Run
ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
