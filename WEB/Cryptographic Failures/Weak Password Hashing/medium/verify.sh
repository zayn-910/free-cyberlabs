#!/bin/sh
[ $# -eq 1 ] || { echo "usage: ./verify.sh FLAG{...}"; exit 2; }
HASH=$(printf '%s\n' "$1" | sha256sum | cut -d' ' -f1)
REAL=$(docker compose exec -T app cat /run/lab/flag.sha256 | tr -d '\r\n')
[ "$HASH" = "$REAL" ] && echo "Correct." || { echo "Not yet."; exit 1; }
