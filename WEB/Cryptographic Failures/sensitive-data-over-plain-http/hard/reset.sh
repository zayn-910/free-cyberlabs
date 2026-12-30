#!/bin/sh
set -eu

cd "$(dirname "$0")"

docker compose down -v
docker compose up -d --build

echo "Lab reset. A new random value and fresh data have been generated."
