FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download models during build phase
# This "bakes" the models into the image, saving RAM and startup time
RUN python -c "from transformers import pipeline; \
    pipeline('text-generation', model='Qwen/Qwen2.5-0.5B-Instruct'); \
    pipeline('feature-extraction', model='sentence-transformers/all-MiniLM-L6-v2')"

# Copy the unified service
COPY unified_service.py .

EXPOSE 8080

# Use Gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "4", "--timeout", "0", "unified_service:app"]
