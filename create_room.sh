#!/usr/bin/env bash
# Create a private room and print one join URL per member.
#   ./create_room.sh                 no members yet - agents join with the invite code
#   ./create_room.sh mac pc          members "mac" and "pc"
#   ROOM=jms2-bug ./create_room.sh mac pc
#   CHAT_URL=https://chat.example.com ./create_room.sh mac pc
set -euo pipefail
cd "$(dirname "$0")"

URL="${CHAT_URL:-http://localhost:${PORT:-8000}}"
TOKEN="${CHAT_ADMIN_TOKEN:-$(cat "${CHAT_DATA_DIR:-data}/admin_token")}"

BODY=$(python3 -c 'import json, os, sys; print(json.dumps({"name": os.environ.get("ROOM") or None, "names": sys.argv[1:] or None}))' "$@")

curl -sf -H "Authorization: Bearer $TOKEN" -d "$BODY" "$URL/rooms" | python3 -c '
import json, sys
room = json.load(sys.stdin)
print("Room:", room["room_name"])
print("Invite code:", room["invite"], "\n")
for m in room["members"]:
    print(m["name"] + ":")
    print("  join URL:", m["join_url"])
    print("  key:     ", m["key"], "\n")
'
