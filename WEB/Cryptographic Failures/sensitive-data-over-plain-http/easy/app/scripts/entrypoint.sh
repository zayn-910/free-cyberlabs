#!/bin/sh
set -eu

DIR=/run/lab
mkdir -p "$DIR"

if [ ! -f "$DIR/flag" ]; then
  umask 077
  PREFIX="FLAG"
  echo "${PREFIX}{$(openssl rand -hex 16)}" > "$DIR/flag"
  sha256sum "$DIR/flag" | cut -d' ' -f1 > "$DIR/flag.sha256"
fi

if [ ! -f "$DIR/secret" ]; then
  umask 077
  openssl rand -hex 32 > "$DIR/secret"
fi

echo "[lab] author: zayn-910"
sh /app/scripts/seed.sh
exec "$@"
