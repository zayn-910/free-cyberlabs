#!/bin/sh
set -eu
DIR=/run/lab
mkdir -p "$DIR"
if [ ! -f "$DIR/flag" ]; then
  umask 077
  echo "FLAG{$(openssl rand -hex 16)}" > "$DIR/flag"
  sha256sum "$DIR/flag" | cut -d' ' -f1 > "$DIR/flag.sha256"
fi
if [ ! -f "${DB_PATH:-/data/clinic.db}" ]; then
  /scripts/seed.sh
fi
exec "$@"
