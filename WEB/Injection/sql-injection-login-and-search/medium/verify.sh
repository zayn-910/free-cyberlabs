#!/bin/sh
set -e

if [ $# -ne 1 ]; then
    echo "usage: ./verify.sh FLAG{...}"
    exit 2
fi

HASH=$(printf '%s\n' "$1" | sha256sum | cut -d' ' -f1)
REAL=$(docker compose exec -T app cat /run/lab/flag.sha256 | tr -d '\r\n')

if [ "$HASH" = "$REAL" ]; then
    echo "Correct. You pulled the hidden note out of the vault."
else
    echo "Not yet — keep going."
    exit 1
fi
