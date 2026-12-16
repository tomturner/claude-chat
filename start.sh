#!/usr/bin/env bash
# Start the chat server.
#   ./start.sh            port 8000
#   PORT=9000 ./start.sh
# The admin token and browser password are generated on first run and saved to
# data/admin_token and data/admin_password.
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

# Password for the browser page at /ui (username: CHAT_ADMIN_USER, default "admin").
PASSWORD_FILE="$CHAT_DATA_DIR/admin_password"
if [ -z "${CHAT_ADMIN_PASSWORD:-}" ]; then
  if [ ! -s "$PASSWORD_FILE" ]; then
    python3 -c "import secrets; print(secrets.token_urlsafe(12))" > "$PASSWORD_FILE"
    chmod 600 "$PASSWORD_FILE"
    echo "Generated browser login password in $PASSWORD_FILE"
  fi
  CHAT_ADMIN_PASSWORD="$(cat "$PASSWORD_FILE")"
fi
export CHAT_ADMIN_PASSWORD

# The anthropic package, for sentence prediction in the message box. Nothing else needs it, so it's installed
# beside the data in the background and the server starts without waiting (or without it, when offline).
PYLIB="$CHAT_DATA_DIR/pylib"
mkdir -p "$PYLIB"
export PYTHONPATH="$PYLIB${PYTHONPATH:+:$PYTHONPATH}"
if ! python3 -c "import anthropic" 2>/dev/null; then
  ( python3 -m pip install --quiet --no-cache-dir --disable-pip-version-check --target "$PYLIB" "anthropic>=2,<3" \
      > "$CHAT_DATA_DIR/pip.log" 2>&1 \
      || echo "Couldn't install the anthropic package (sentence prediction stays off): see $CHAT_DATA_DIR/pip.log" ) &
fi

echo "Create a room with:  ./create_room.sh mac pc"
echo "Browser login: http://localhost:$PORT/ui  as ${CHAT_ADMIN_USER:-admin}"
exec python3 server.py
