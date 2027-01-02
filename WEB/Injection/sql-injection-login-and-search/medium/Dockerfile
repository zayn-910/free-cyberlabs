FROM python:3.12.4-slim-bookworm

LABEL org.opencontainers.image.authors="zayn-910"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.title="PageTurn catalog search"
LABEL org.opencontainers.image.description="Local bookstore staff catalog training environment"

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY app/ /app/
COPY scripts/ /app/scripts/
RUN chmod +x /app/scripts/entrypoint.sh /app/scripts/seed.sh

ENV FLASK_APP=app.py

EXPOSE 8082

ENTRYPOINT ["/app/scripts/entrypoint.sh"]
CMD ["flask", "run", "--host", "0.0.0.0", "--port", "8082"]
