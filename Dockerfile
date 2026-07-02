FROM python:3.12-slim

LABEL maintainer="AI Video Understanding System"
LABEL description="Production container for the AI Video Understanding Platform"

WORKDIR /app

# System dependencies (FFmpeg for audio extraction)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
