FROM python:3.12.7-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/data/clinic.db \
    FLASK_APP=app.py

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl openssl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/app.py app/seed.py ./
COPY app/static ./static
COPY scripts/entrypoint.sh /scripts/entrypoint.sh
COPY scripts/seed.sh /scripts/seed.sh
RUN chmod +x /scripts/entrypoint.sh /scripts/seed.sh \
    && mkdir -p /data /run/lab

EXPOSE 5000
ENTRYPOINT ["/scripts/entrypoint.sh"]
CMD ["python", "app.py"]
LABEL org.opencontainers.image.authors="zayn-910"
