#!/bin/sh
set -eu
docker compose down -v
docker compose up -d --build
echo "Lab reset. New flag generated. Open http://127.0.0.1:8082"
