FROM python:3.9-slim

WORKDIR /app

# Install only essential dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the script
COPY download_and_infer.py .

# Environment variables to optimize for size and speed
ENV PYTHONUNBUFFERED=1
ENV TRANSFORMERS_CACHE=/tmp/huggingface

# Port 8080 is standard for many cloud providers
EXPOSE 8080

CMD ["python", "download_and_infer.py"]
