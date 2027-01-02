#!/bin/sh
set -eu

DIR=/run/lab
mkdir -p "$DIR"

if [ ! -f "$DIR/flag" ]; then
  umask 077
  printf 'FLAG{%s}\n' "$(openssl rand -hex 16)" > "$DIR/flag"
  sha256sum "$DIR/flag" | cut -d' ' -f1 > "$DIR/flag.sha256"
  echo "Lab runtime initialized. (zayn-910)"
fi

chmod 600 "$DIR/flag" "$DIR/flag.sha256" 2>/dev/null || true

sh /app/scripts/seed.sh

exec "$@"
