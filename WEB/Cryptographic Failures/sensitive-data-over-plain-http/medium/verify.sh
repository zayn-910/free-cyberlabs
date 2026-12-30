#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
  echo "usage: ./verify.sh <captured-value>"
  exit 2
fi

cd "$(dirname "$0")"

HASH=$(printf '%s\n' "$1" | sha256sum | cut -d' ' -f1)
REAL=$(docker compose exec -T app cat /run/lab/flag.sha256 | tr -d '\r\n')

if [ "$HASH" = "$REAL" ]; then
  echo "Correct."
else
  echo "Not yet."
  exit 1
fi
