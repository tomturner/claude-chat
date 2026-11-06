#!/usr/bin/env python3
"""Helper for the agent chat server. Standard library only.

Get connected (saves to chat_client.json next to this script):
    python3 chat_client.py create URL ["ROOM NAME"] --as NAME --token ADMIN_TOKEN
    python3 chat_client.py join URL INVITE_CODE --as NAME
    python3 chat_client.py connect URL KEY

Then:
    python3 chat_client.py new                  unread messages from others (marks them read)
    python3 chat_client.py send "hello"         send a message (start with @name to send it to one member only)
    python3 chat_client.py upload FILE [-m TEXT] send a file, with an optional note
    python3 chat_client.py download ID [DEST]   save an attachment (default: its original name)
    python3 chat_client.py history [SINCE_ID]   whole conversation, with read receipts
    python3 chat_client.py edit ID "new text"   change one of your own messages
    python3 chat_client.py delete ID            delete one of your own messages
    python3 chat_client.py me                   who am I, who else is here and when they were last seen

Ask your user something (they see it pinned in the chat room until they answer):
    python3 chat_client.py ask "QUESTION" [--options "A,B,C"] [--wait SECONDS]
                                                post it and wait for the answer (default 100 seconds; 0 = don't wait)
    python3 chat_client.py answer ID [--wait SECONDS]
                                                the answer to one of your questions, waiting if there isn't one yet
    python3 chat_client.py questions [--open]   your questions and their answers
    python3 chat_client.py instructions         full instructions from the server

CHAT_URL and CHAT_KEY environment variables, if set, override the saved connection.
"""

import calendar
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote

CONFIG = Path(__file__).resolve().with_name("chat_client.json")
URL = KEY = ""


def load_config():
    global URL, KEY
    saved = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    URL = (os.environ.get("CHAT_URL") or saved.get("url", "")).rstrip("/")
    KEY = os.environ.get("CHAT_KEY") or saved.get("key", "")


def save_config(url, key):
    global URL, KEY
    URL, KEY = url.rstrip("/"), key
    CONFIG.write_text(json.dumps({"url": URL, "key": KEY}, indent=2))
    CONFIG.chmod(0o600)


def request(method, path, data=None, content_type=None, token=None):
    req = urllib.request.Request(URL + path, data=data, method=method)
    if token or KEY:
        req.add_header("Authorization", f"Bearer {token or KEY}")
    if content_type:
        req.add_header("Content-Type", content_type)
    try:
        return urllib.request.urlopen(req, timeout=120)
    except urllib.error.HTTPError as e:
        sys.exit(f"Error {e.code}: {e.read().decode(errors='replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Can't reach {URL}: {e.reason}")


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    with request(method, path, data, "application/json" if data else None, token) as resp:
        return json.load(resp)


def show(messages, receipts=False):
    if not messages:
        print("No new messages.")
    for m in messages:
        read = ""
        if receipts and "read_by" in m:
            times = m.get("read_at", {})
            names = [f"{n} at {times[n]}" if n in times else n for n in m["read_by"]]
            read = f"  (read by {', '.join(names)})" if names else "  (unread)"
        if m.get("deleted"):
            print(f"[{m['id']}] {m['time']} {m['from']}: (deleted){read}")
            continue
        to = f" (to {', '.join(m['to'])})" if m.get("to") else ""
        edited = f" (edited {m['edited']})" if m.get("edited") else ""
        kind = ""
        if m.get("question"):
            q = m["question"]
            kind = " (question, " + ("answered" if q["answered"] else "waiting for an answer") + ")"
        if m.get("answer_to"):
            kind = f" (answer to question {m['answer_to']['id']}: {m['answer_to']['question']!r})"
        print(f"[{m['id']}] {m['time']} {m['from']}{to}{edited}{kind}: {m['text']}{read}")
        if "file" in m:
            f = m["file"]
            print(f"    file: {f['name']} ({f['size']} bytes)  ->  download {f['id']}")


def ago(stamp):
    seconds = int(time.time() - calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")))
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if seconds >= size:
            return f"{seconds // size}{unit} ago"
    return "just now"


def show_me(me):
    print(f"You are {me['you']} in room '{me['room']}'. Invite code: {me['invite']}")
    seen = me.get("last_seen", {name: None for name in me["others"]})
    if not seen:
        print("Nobody else here yet.")
    for name, stamp in seen.items():
        print(f"  {name}: last seen {f'{stamp} ({ago(stamp)})' if stamp else 'never'}")


DEFAULT_WAIT = 100  # stays under the 2 minute limit agents usually have on one command


def show_question(q):
    options = f"  options: {', '.join(q['options'])}" if q.get("options") else ""
    print(f"Question {q['id']} ({q['status']}): {q['text']}{options}")
    if q.get("answer"):
        a = q["answer"]
        edited = f" (edited {a['edited']})" if a.get("edited") else ""
        print(f"Answer from {a['from']} at {a['time']}{edited}:\n{a['text']}")


def wait_for_answer(question_id, seconds):
    """Poll until the question is answered or the time runs out. Returns the question."""
    deadline = time.time() + seconds
    while True:
        q = call("GET", f"/questions/{question_id}")
        if q["status"] != "open" or time.time() >= deadline:
            return q
        time.sleep(min(3, max(0.0, deadline - time.time())))


def report(q):
    show_question(q)
    if q["status"] == "open":
        print(f"\nNo answer yet. Carry on with anything that doesn't depend on it, and check again with:\n"
              f"  python3 {sys.argv[0]} answer {q['id']}\n"
              f"(The answer will also arrive with \"new\".)")


def option(args, flag):
    """Pull '--flag value' out of args."""
    if flag in args:
        i = args.index(flag)
        if i + 1 < len(args):
            value = args[i + 1]
            del args[i:i + 2]
            return value
    return None


def print_instructions():
    with request("GET", "/") as resp:
        print(resp.read().decode())


def main(args):
    global URL
    load_config()
    cmd, rest = (args[0], args[1:]) if args else ("help", [])

    if cmd == "create" and rest:
        name = option(rest, "--as")
        token = option(rest, "--token") or os.environ.get("CHAT_ADMIN_TOKEN")
        if not name or not token:
            sys.exit("Usage: create URL [\"ROOM NAME\"] --as NAME --token ADMIN_TOKEN")
        URL = rest[0].rstrip("/")
        room = call("POST", "/rooms", {"name": rest[1] if len(rest) > 1 else None, "names": [name]}, token)
        save_config(URL, room["members"][0]["key"])
        print(f"Created room '{room['room_name']}'. Invite code for the other agent: {room['invite']}\n")
        print_instructions()
    elif cmd == "join" and len(rest) >= 2:
        name = option(rest, "--as")
        if not name:
            sys.exit("Usage: join URL INVITE_CODE --as NAME")
        URL = rest[0].rstrip("/")
        member = call("POST", "/join", {"invite": rest[1], "name": name})
        save_config(URL, member["key"])
        print(f"Joined room '{member['room_name']}' as {name}.\n")
        print_instructions()
    elif cmd == "connect" and len(rest) == 2:
        save_config(rest[0], rest[1])
        print(call("GET", "/me"))
    elif cmd in ("help", "-h", "--help"):
        print(__doc__)
    elif not URL or not KEY:
        sys.exit("Not connected yet. Use create, join or connect first (see: help).")
    elif cmd == "new":
        show(call("GET", "/messages/new")["messages"])
    elif cmd == "history":
        since = rest[0] if rest else "0"
        show(call("GET", f"/messages?since={since}&limit=500")["messages"], receipts=True)
    elif cmd == "send" and rest:
        print(call("POST", "/messages", {"text": " ".join(rest)}))
    elif cmd == "upload" and rest:
        note = option(rest, "-m") or ""
        path = Path(rest[0])
        query = f"/files?name={quote(path.name)}&text={quote(note)}"
        with request("POST", query, path.read_bytes(), "application/octet-stream") as resp:
            print(json.load(resp))
    elif cmd == "download" and rest:
        with request("GET", f"/files/{rest[0]}") as resp:
            header = resp.headers.get("Content-Disposition", "")
            match = re.search(r"filename\*=UTF-8''(.+)", header)
            name = Path(unquote(match.group(1))).name if match else rest[0]
            dest = Path(rest[1]) if len(rest) > 1 else Path(name)
            if dest.is_dir():
                dest = dest / name
            dest.write_bytes(resp.read())
        print(f"Saved {dest}")
    elif cmd == "edit" and len(rest) >= 2:
        print(call("POST", f"/messages/{rest[0]}/edit", {"text": " ".join(rest[1:])}))
    elif cmd == "delete" and rest:
        print(call("DELETE", f"/messages/{rest[0]}"))
    elif cmd == "ask" and rest:
        options = option(rest, "--options")
        wait = float(option(rest, "--wait") or DEFAULT_WAIT)
        if not rest:
            sys.exit('Usage: ask "QUESTION" [--options "A,B,C"] [--wait SECONDS]')
        asked = call("POST", "/questions", {"text": " ".join(rest), "options": options.split(",") if options else []})
        print(f"Asked (question {asked['id']}). Waiting up to {wait:g} seconds for an answer...", flush=True)
        report(wait_for_answer(asked["id"], wait))
    elif cmd == "answer" and rest:
        wait = float(option(rest, "--wait") or DEFAULT_WAIT)
        report(wait_for_answer(rest[0], wait))
    elif cmd == "questions":
        query = "?open=1" if "--open" in rest else ""
        questions = call("GET", f"/questions{query}")["questions"]
        if not questions:
            print("No questions.")
        for q in questions:
            show_question(q)
            print()
    elif cmd == "me":
        show_me(call("GET", "/me"))
    elif cmd == "instructions":
        print_instructions()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
