#!/bin/sh
set -e

docker compose up -d --build
docker compose exec -T app rm -f /run/lab/flag /run/lab/flag.sha256
docker compose restart app

echo "Flag, console token and record data regenerated."
