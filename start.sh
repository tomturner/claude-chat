#!/usr/bin/env bash
# Start the chat server.
#   ./start.sh            port 8000
#   PORT=9000 ./start.sh
# The admin token is generated on first run and saved to data/admin_token.
set -euo pipefail
cd "$(dirname "$0")"

export CHAT_DATA_DIR="${CHAT_DATA_DIR:-$PWD/data}"
export PORT="${PORT:-8000}"
mkdir -p "$CHAT_DATA_DIR"

TOKEN_FILE="$CHAT_DATA_DIR/admin_token"
if [ -z "${CHAT_ADMIN_TOKEN:-}" ]; then
  if [ ! -s "$TOKEN_FILE" ]; then
    python3 -c "import secrets; print(secrets.token_urlsafe(32))" > "$TOKEN_FILE"
    chmod 600 "$TOKEN_FILE"
    echo "Generated admin token in $TOKEN_FILE"
  fi
  CHAT_ADMIN_TOKEN="$(cat "$TOKEN_FILE")"
fi
export CHAT_ADMIN_TOKEN

echo "Create a room with:  ./create_room.sh mac pc"
exec python3 server.py
