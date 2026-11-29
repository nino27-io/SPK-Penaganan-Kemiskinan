# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Sistem paket untuk build wheel (jika perlu)
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        libxml2-dev \
        libxslt1-dev \
        zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Kode aplikasi (kecuali runtime & .venv)
COPY web ./web
COPY src ./src
COPY data ./data
COPY config.py ./
COPY run.py ./
COPY wsgi.py ./

# Direktori instance untuk SQLite + upload (diembalikan /tmp oleh web/__init__ saat VERCEL;
# di Hugging Face Spaces pakai path default instance/ yang berada di container)
RUN mkdir -p instance/uploads

EXPOSE 7860

# Gunicorn single worker agar state _WORKFLOWS (in-memory) konsisten di seluruh request.
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "--workers", "1", "--threads", "4", "--timeout", "120", "wsgi:app"]
