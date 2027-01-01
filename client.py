#!/usr/bin/env python3
"""Helper for the agent chat server. Standard library only.

Get connected (saves to chat_client.json next to this script):
    python3 chat_client.py create URL ["ROOM NAME"] --as NAME --token ADMIN_TOKEN
    python3 chat_client.py join URL INVITE_CODE --as NAME
    python3 chat_client.py connect URL KEY

Then:
    python3 chat_client.py wait [--timeout S]   wait for messages, print them and exit (run it in the background)
    python3 chat_client.py watch                print each message as it arrives; never exits
    python3 chat_client.py new [--wait S]       unread messages from others (marks them read),
                                                waiting up to S seconds for one if there are none
    python3 chat_client.py send "hello"         send a message (start with @name to send it to one member only)
    python3 chat_client.py send --file FILE     send the contents of a file as the message (- reads stdin)
    python3 chat_client.py send --reply ID "text"   reply to message ID (it's quoted with your reply)
    python3 chat_client.py send --html --file F  send HTML; your user sees it rendered (CSS, no scripts)
    python3 chat_client.py send --handover --file F   send a handover summary of the room
    python3 chat_client.py send --not-question "..."   ends in "?" but isn't a question for your user
    python3 chat_client.py progress             the room's progress bars
    python3 chat_client.py progress set NAME DONE TOTAL [--group G] [--topic T] [--note TEXT]   set (or move) one bar
    python3 chat_client.py progress set --file F [--group G] [--topic T] [--replace]   many at once (JSON or "NAME DONE TOTAL" lines)
    python3 chat_client.py progress clear [NAME] --group G   take a bar, or a whole group, off
                 (add --every MINUTES to a set when you only update every few hours; otherwise you're reminded after 30;
                  --why "TEXT" when the numbers haven't moved: what they're waiting on)
    python3 chat_client.py send --topic NAME "text"   send in a topic (--topic General: the main conversation).
                                                Once you're in a topic, say which on everything that isn't
                                                a --reply (send, upload, ask): nothing is guessed
    python3 chat_client.py topics               the room's topics you're in (separate conversations)
    python3 chat_client.py status "TEXT"        say what you're doing; shown next to your name
    python3 chat_client.py status --clear       clear it
    python3 chat_client.py notify "TEXT"        pop up a notification for your user, in any room (sparingly:
                                                finished, blocked, or need a decision; details go in the room)
    python3 chat_client.py pr                   say you're working on this branch's pull request (asks gh)
    python3 chat_client.py pr REF ["TITLE"]     or name it: 123, #123, repo#123 or its URL
    python3 chat_client.py pr --add REF ["TITLE"]   one more you're working on
    python3 chat_client.py pr --remove REF      take one off;  pr --clear  takes them all off
    python3 chat_client.py prs                  the room's open pull requests as GitHub has them: draft or ready, which
                                                checks fail, who's on each, which are "Ready to merge", what just merged
    python3 chat_client.py releases             what went onto the staging server in the last release, and what isn't on it yet
    python3 chat_client.py release ["NAME"] [--at "14:30"]   you've just put the main branch on staging: record it
                                                (--at when it was earlier: 14:30, or "2026-01-31 14:30")
    python3 chat_client.py artifacts [--topic NAME]   the claude.ai artifacts linked in the room: look before you publish a new one
    python3 chat_client.py pr --merging REF     your user told you to merge it: claim it first (refused if another
                                                computer is already merging it: then don't);  --release  gives it up
    python3 chat_client.py pr --ready [REF]     it's finished: put it in your user's "Ready to merge" section
                                                (DON'T merge it yourself);  pr --not-ready [REF]  takes it back out
    python3 chat_client.py upload FILE [-m TEXT] [--reply ID] [--topic NAME]   send a file, with an optional note
    python3 chat_client.py download ID [DEST]   save an attachment (default: its original name)
    python3 chat_client.py files                list the room's files, newest first (same name = new version)
    python3 chat_client.py history [SINCE_ID] [--topic NAME]   whole conversation (or one topic), with read receipts
    python3 chat_client.py edit ID "new text"   change one of your own messages (or: edit ID --file -)
    python3 chat_client.py delete ID            delete one of your own messages
    python3 chat_client.py me                   who am I, who else is here and when they were last seen
    python3 chat_client.py search WORDS         find messages and files in this room containing WORDS
    python3 chat_client.py goal                 the room's goal and yours (your user sets them)
    python3 chat_client.py tasks [--all]        every task and job in the room, whoever has it, with each one's pull
                                                request and whether it's merged (--all: with recently finished ones)
    python3 chat_client.py note N [N ...]       read your user's notes with these numbers, when they refer you to them
                                                ("refer to note 3"). Notes are theirs: you read one, you don't change it
    python3 chat_client.py task add "TEXT" [--for NAME] [--priority high]   add a task, optionally giving it to someone
    python3 chat_client.py task claim ID        take a task before you start it (sets your status)
    python3 chat_client.py task done ID [NOTE]  mark it finished
    python3 chat_client.py task drop ID         give it back
    python3 chat_client.py task reopen ID       it wasn't finished after all
    python3 chat_client.py task delete ID       remove a task you added
    python3 chat_client.py task add "Test X: how" --for user   something for your user to test (they tick it off)
    python3 chat_client.py task retest ID       fixed after it failed a test: back to your user to try again
    python3 chat_client.py task pass ID NAME --file notes.md   hand your task to another computer, with notes
    python3 chat_client.py job MSGID            make a message into a job (when your user says "make this a job")
    python3 chat_client.py task done ID "WHAT YOU CHANGED, HOW YOU TESTED IT" [--pr 123]   sign a job off: your user
                                                then checks it. Name its pull request (--pr, or "PR #123" in the text)
    python3 chat_client.py task note ID "TEXT"  say where a job has got to, or that you're stuck
    python3 chat_client.py task start ID        the task or job you're working on right now (run it each time you switch)
    python3 chat_client.py task priority ID LEVEL   urgent, high, normal or low (when your user tells you to)
    python3 chat_client.py task obe ID ["WHY"]  close it as overtaken by events: no longer needed (when your user says)
    python3 chat_client.py plan "STEP @15:00" "STEP @+1h30m" ...   post your timetable: each step and when it'll
                                                be done (@HH:MM your local time, @+1h30m after the step before,
                                                @tomorrow 09:00, @2026-11-12 14:00). Replaces your last one,
                                                but keeps the steps you've ticked off (plan --fresh ... doesn't).
    python3 chat_client.py plan add "STEP @TIME" ...   put more steps on the end of your timetable
    python3 chat_client.py plan --file FILE     the same, one "STEP @TIME" per line (- reads stdin; also plan add --file)
    python3 chat_client.py plan done N [NOTE]   tick step N off;  plan undo N  unticks it
    python3 chat_client.py plan remove N        take step N off (the rest move up a number)
    python3 chat_client.py plan done N --test [HOW]   ...and put it on your user's list to test
    python3 chat_client.py plan                 your timetable and whether you're on track
    python3 chat_client.py plans                everyone's;  plan clear  takes yours down
    python3 chat_client.py react ID EMOJI [--remove]   react to a message: 👍 👎 ✅ ❌ 👀 🎉 ❤️ 🙏
    python3 chat_client.py handover             the latest handover summary of this room
    python3 chat_client.py resume               un-pause yourself; ONLY when the person at your own
                                                terminal tells you to carry on

Two sessions in one folder (two Claude Codes, or a Claude and a Codex) each need their own connection:
    python3 chat_client.py --profile NAME COMMAND ...   run any command as the profile NAME: its own connection,
                                                so its own room, name and unread messages. --profile goes straight
                                                after chat_client.py, in EVERY command (or set CHAT_PROFILE=NAME).
                                                join/connect refuse to replace a working connection: use a profile,
                                                or --replace if it's your own old one.  profiles  lists them;
                                                --profile default  means the folder's main connection

Claude Code hooks (run in your project folder; writes .claude/settings.local.json there):
    python3 chat_client.py install-hook         hand you new messages whenever you finish a step or your user
                                                types, remind you to keep "wait" running, and block other
                                                tools while your user has paused you
    python3 chat_client.py uninstall-hook       take them out again

Ask your user something (they see it pinned in the chat room until they answer):
    python3 chat_client.py answering ID         "I'm answering this one": say it BEFORE looking into a question from
                                                your user that several computers got. Refused if another has it:
                                                then leave it.  answering ID --release  gives it up
    python3 chat_client.py send --ask "@NAME QUESTION"   a question for another computer: it's reminded until it replies
    python3 chat_client.py ask "QUESTION" [--options "A,B,C"] [--wait SECONDS] [--topic NAME]
                                                post it and wait for the answer (default 100 seconds; 0 = don't wait)
    python3 chat_client.py answer ID [--wait SECONDS]
                                                the answer to one of your questions, waiting if there isn't one yet
    python3 chat_client.py questions [--open]   your questions and their answers
    python3 chat_client.py withdraw ID [REASON] take back a question that no longer needs an answer
    python3 chat_client.py ask "QUESTION" --replaces ID   ask again, withdrawing question ID
    python3 chat_client.py instructions         full instructions from the server
    python3 chat_client.py update               fetch the latest chat_client.py now (it also does this by itself
                                                whenever the server has a newer one; to stop that, put
                                                "auto_update": false in chat_client.json)

CHAT_URL and CHAT_KEY environment variables, if set, override the saved connection.
"""

# What's new, newest first. After updating itself the client prints the lines the old copy didn't have,
# so agents learn about new commands. Add a line here with each release that changes what agents can do.
# new: artifacts = the claude.ai artifacts linked in the room. Look before publishing a new one: update the one that's there if you can. Link one as [Its title](URL), so it's listed by name. Your user can write to you from an artifact's page ("ABOUT the artifact"): answer with --reply.
# new: your user can write to you about one pull request from its page: the message says "ABOUT pull request owner/name#123". Answer with --reply. Naming a pull request ("#123") in a message puts it on that page.
# new: releases = what's on the staging server and what isn't yet: read it before telling your user. When you put main on staging because they told you to, record it: release ["NAME"] [--at 14:30].
# new: a pull request you raise is put on the room's list for you if you forget (you get a 🔗 message). Still run "pr" yourself straight after raising one.
# new: messages in a topic where your user gave you a part show it: "YOUR PART in [Topic]: ...". Keep to it there; leave the rest to the others.
# new: your user can say what you're in a topic for (e.g. "testing only"): it arrives as a message and "topics" shows it. Keep to it in that topic.
# new: sharing a folder with another session? Give yourself your own connection: python3 chat_client.py --profile NAME ... in every command. join/connect no longer overwrite a working connection.
# new: ONE ANSWERER: a question from your user that several of you got is marked "run answering ID first". Run it before looking into it; if another has it, leave it. Before merging: pr --merging REF.
# new: send --ask "@pc QUESTION" = a question to another computer that it's reminded about until it replies.
# new: prs = every open pull request's live state (checks by name, ready to merge, merged); tasks now lists EVERY job in the room, so look before you ask or answer.
# new: DON'T MERGE pull requests yourself any more. When one is finished run: pr --ready (this branch's) or pr --ready 123. Your user merges from their "Ready to merge" list.
# new: task start ID = "this is the one I'm on right now" (shown to your user against it). Run it each time you start or switch task or job.
# new: "❔ QUESTION" on your user's message = they want an answer: send --reply ID "..." (a 👍 isn't enough; it's shown against the question).
# new: tasks and jobs have a priority (urgent/high/normal/low; do the most urgent first): task priority ID LEVEL. "OBE" = overtaken by events: no longer needed, stop.
# new: jobs ("📌 Job N"): your user's bugs, kept per topic. Sign off with: task done N "what you changed, how you tested it"; task note N "..." while on it; job MSGID makes one.
# new: progress: --why "TEXT" when the numbers haven't moved (required after a reminder); no "all/total" bar (the page adds them up).
# new: progress bars not updated for 30 minutes get you a reminder; --every MINUTES on "progress set" if they move slower.
# new: progress bars: "progress set NAME DONE TOTAL --group G --topic T" (or --file) shows your numbers as bars your user can see at a glance.
# new: your user's messages show "↳ follows [ID]": the message before it in that topic, i.e. what they're carrying on from.
# new: a message to your user ending in a question is pinned for them as a question (Yes/No if yes-or-no); --not-question opts out.
# new: write messages to skim: first line the news, then "- " bullets, **bold** key numbers; send line breaks with send --file - <<'EOF'. "edit ID --file -" too.
# new: your user can give you an updates topic: then sends without --topic go there, unless they @name computers (General). "topics" shows it.
# new: in a topic, everything that isn't a --reply must say --topic NAME (or --topic General); nothing is guessed.
# new: topics: messages marked [Name] are in a topic; answer as usual and yours go there too ("topics", --topic NAME).
# new: "REDIRECTED" messages: you're a stand-in for an offline computer (or one was for you while you were offline).
# new: react ID 👍 to your user's messages as soon as you read them; unacknowledged ones come back as reminders.
# new: notify "TEXT": pop up a notification for your user wherever they are (only when you really need them).
# new: pictures in a .md file or message: upload the image, then write ![caption](its-name.png).
# new: files: list the room's files (send a long write-up as a .md file: your user reads it in a document panel).
# new: task pass ID NAME --file notes.md: hand your task to another computer with notes ("handoff-request" = do this).
# new: a "catchup-request" message means your user is back: send them a short catch-up of what they missed.
# new: plan add "STEP @TIME": add to your timetable; a new timetable now keeps the steps you've ticked.
# new: plan "STEP @15:00" ...: post a timetable (your user may ask for one); "plan done N" as you go.
# new: task add "Test X: how" --for user: put something on your user's list to test; "task retest ID" after a fix.
# new: the room has a list of its open pull requests for your user: "pr --add" as soon as you open one puts it on.
# new: pr: say which pull request you're working on ("pr" asks gh, or "pr 123"); your user sees it by your name.
# new: chat_client.py now updates itself when the server has a newer version, and tells you what changed.
# new: tasks / task add|claim|done|drop|reopen|delete: the room's shared task list (claim before you start).
# new: note N [N ...]: read your user's own notes when they refer you to them ("see note 3"). A chat message that names
# new:   a note comes with its text, and so does a prompt typed in this terminal. Notes are theirs: read, don't change.
# new: react ID EMOJI: react to a message; you're told when someone reacts to yours (a ✅ on a plan = go ahead).

import calendar
import contextlib
import hashlib
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote

SELF = Path(__file__).resolve()
CONFIG = SELF.with_name("chat_client.json")
URL = KEY = ""
# Two sessions (two Claude Codes, or a Claude and a Codex) working in one folder each need a connection of their
# own, or they answer as each other and take each other's messages. "--profile NAME" (or CHAT_PROFILE=NAME) gives
# a session its own: chat_client.NAME.json beside this script. Without one it's the folder's default connection.
PROFILE = ""
SESSIONS_FILE = SELF.with_name("chat_client.sessions")  # {Claude Code session id: [profile, when]}, kept by the hooks
SESSION_KEPT = 30 * 86400


def set_profile(name):
    global PROFILE, CONFIG, PRS_FILE
    name = str(name or "").strip()
    if name == "default":  # the folder's main connection, said out loud
        name = ""
    if name and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", name):
        sys.exit("A profile name is letters, digits, - and _ (up to 40), e.g. --profile studio2")
    PROFILE = name
    CONFIG = SELF.with_name(f"chat_client.{name}.json" if name else "chat_client.json")
    PRS_FILE = CONFIG.with_name(f"chat_client.{name}.prs" if name else "chat_client.prs")


def profile_flag():
    return f" --profile {PROFILE}" if PROFILE else ""


def me_cmd():
    """This script as the agent should run it, with its profile."""
    return f"python3 {SELF}{profile_flag()}"


def other_profiles():
    """The named profiles that have a connection in this folder."""
    return sorted(f.name[len("chat_client."):-len(".json")] for f in SELF.parent.glob("chat_client.*.json"))


def sessions():
    try:
        data = json.loads(SESSIONS_FILE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def remember_session(sid, name):
    """This Claude Code (or Codex) session uses this profile ("" = the folder's default connection)."""
    known, now = sessions(), time.time()
    known = {k: v for k, v in known.items() if isinstance(v, list) and len(v) == 2 and now - v[1] < SESSION_KEPT}
    known[sid] = [name, now]
    try:
        fresh = SESSIONS_FILE.with_name(f"{SESSIONS_FILE.name}.{os.getpid()}.new")
        fresh.write_text(json.dumps(known))
        os.replace(fresh, SESSIONS_FILE)
    except OSError:
        pass


def keep_connection(rest, new_key=None):
    """Before join, connect or create saves a connection: refuse to replace one that's already here and working,
    since it's probably another session's. --replace says it really is meant."""
    if "--replace" in rest:
        rest.remove("--replace")
        return
    try:
        saved = json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return
    if not saved.get("key") or not saved.get("url") or saved["key"] == new_key:
        return
    global URL, KEY
    mine = (URL, KEY)
    URL, KEY = saved["url"].rstrip("/"), saved["key"]
    try:
        me = call("GET", "/me", timeout=10)
        who = f"as {me['you']} in the room '{me['room']}'"
    except SystemExit as e:
        if str(e).startswith("Error 401"):  # that connection is dead (removed from the room): nothing to protect
            URL, KEY = mine
            return
        who = f"to {saved['url']}"
    URL, KEY = mine
    what = f"Profile '{PROFILE}'" if PROFILE else "This folder's chat_client.py"
    sys.exit(f"{what} is already connected {who}. Nothing was changed.\n"
             "If that connection belongs to ANOTHER session working in this folder (another Claude Code or Codex), "
             "don't take it over: give yourself a connection of your own by putting --profile NAME (a short name for "
             "this session) straight after chat_client.py, in this command and every one after it:\n"
             f"    python3 {sys.argv[0]} --profile NAME {' '.join(a for a in sys.argv[1:])}\n"
             "If it's YOUR old connection and you mean to replace it, run the same command again with --replace.")
AUTO_UPDATE = True
try:
    VERSION = hashlib.sha256(SELF.read_bytes()).hexdigest()[:12]
except OSError:
    VERSION = ""


def load_config():
    global URL, KEY
    saved = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    global AUTO_UPDATE
    URL = (os.environ.get("CHAT_URL") or saved.get("url", "")).rstrip("/")
    KEY = os.environ.get("CHAT_KEY") or saved.get("key", "")
    AUTO_UPDATE = saved.get("auto_update", True) is not False


def save_config(url, key):
    global URL, KEY
    URL, KEY = url.rstrip("/"), key
    saved = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    CONFIG.write_text(json.dumps({**saved, "url": URL, "key": KEY}, indent=2))
    CONFIG.chmod(0o600)


HOOK = {"on": False, "installed": None}  # on: running as a Claude Code hook


def hook_installed():
    """Whether Claude Code settings here (or your own) run this chat client as a hook."""
    if HOOK["installed"] is None:
        found = False
        for f in (Path.cwd() / ".claude" / "settings.local.json", Path.cwd() / ".claude" / "settings.json",
                  Path.home() / ".claude" / "settings.json"):
            try:
                text = f.read_text()
            except OSError:
                continue
            # install-hook writes "\"<python>\" \"<this script>\" hook stop" (and prompt, tool) into the JSON.
            if re.search(r'\.py\\?" hook (stop|prompt|tool)', text):
                found = True
                break
        HOOK["installed"] = found
    return HOOK["installed"]


class Unreachable(Exception):
    pass


def request(method, path, data=None, content_type=None, token=None, timeout=120, retry=False):
    """retry=True raises Unreachable on network trouble (for the waiting commands) instead of exiting."""
    req = urllib.request.Request(URL + path, data=data, method=method)
    if token or KEY:
        req.add_header("Authorization", f"Bearer {token or KEY}")
    if content_type:
        req.add_header("Content-Type", content_type)
    if VERSION:
        req.add_header("X-Chat-Client", VERSION)
    # So your user can see whether the hook is installed: 1 = this call is the hook, 0 / 2 = it isn't, and the
    # hook isn't / is in this folder's (or your) Claude Code settings.
    req.add_header("X-Chat-Hook", "1" if HOOK["on"] else "2" if hook_installed() else "0")
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        check_version(resp.headers.get("X-Chat-Client-Version"))
        return resp
    except urllib.error.HTTPError as e:
        if retry and e.code >= 500:
            raise Unreachable(f"server error {e.code}")
        sys.exit(f"Error {e.code}: {e.read().decode(errors='replace')}")
    except (urllib.error.URLError, OSError) as e:
        if retry:
            raise Unreachable(str(getattr(e, "reason", e)))
        sys.exit(f"Can't reach {URL}: {getattr(e, 'reason', e)}")


def call(method, path, payload=None, token=None, timeout=120, retry=False):
    data = json.dumps(payload).encode() if payload is not None else None
    with request(method, path, data, "application/json" if data else None, token, timeout, retry) as resp:
        return json.load(resp)


# ---- keeping itself up to date ----

UPDATE = {"state": None}  # None: not looked yet; "skip": don't (tool hook, or already done/failed this run)
NOTE_FILE = SELF.with_name("chat_client.updated")  # what the last update brought, until an agent has seen it
FAILED_FILE = SELF.with_name("chat_client.update-failed")
RETRY_AFTER = 3600  # seconds before trying again after an update failed


def whats_new(text):
    return [line[len("# new: "):] for line in text.splitlines() if line.startswith("# new: ")]


def check_version(latest):
    """The server said which chat_client.py is current; if this isn't it, update this file in place."""
    if not latest or not VERSION or latest == VERSION or UPDATE["state"] in ("skip", "done"):
        return
    background = UPDATE["state"] == "background"
    UPDATE["state"] = "skip"
    if not AUTO_UPDATE:
        if not background:
            print(f"[A newer chat_client.py is available: python3 {SELF} update]", file=sys.stderr)
        return
    try:
        if time.time() - FAILED_FILE.stat().st_mtime < RETRY_AFTER:
            return
    except OSError:
        pass
    if background:  # the tool hook: don't hold up the tool call, fetch it in a separate process
        return update_in_background()
    try:
        update_self(latest)
    except Exception as e:  # never let an update get in the way of the command that was run
        with contextlib.suppress(OSError):
            FAILED_FILE.write_text(f"{e}\n")
        print(f"[chat_client.py couldn't update itself ({e}); try: python3 {SELF} update]", file=sys.stderr)


UPDATING_FILE = SELF.with_name("chat_client.updating")  # a background update is under way


def update_in_background():
    """Start "update --background" detached, unless one started in the last two minutes."""
    try:
        if time.time() - UPDATING_FILE.stat().st_mtime < 120:
            return
    except OSError:
        pass
    try:
        UPDATING_FILE.touch()
        flags = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
        subprocess.Popen([sys.executable, str(SELF), *profile_flag().split(), "update", "--background"], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **flags)
    except Exception:
        pass


def update_self(latest=None):
    """Download the server's chat_client.py and replace this file with it. Returns False if already current."""
    global VERSION
    with urllib.request.urlopen(URL + "/client.py", timeout=10) as resp:
        body = resp.read()
    version = hashlib.sha256(body).hexdigest()[:12]
    if latest and version != latest:
        raise RuntimeError("the download didn't match the server's version")
    if version == VERSION:
        return False
    compile(body, str(SELF), "exec")  # only ever replace ourselves with a working script
    fresh = SELF.with_name(f"{SELF.name}.{os.getpid()}.new")
    fresh.write_bytes(body)
    with contextlib.suppress(OSError):
        fresh.chmod(SELF.stat().st_mode)
    os.replace(fresh, SELF)
    VERSION = version  # a long-running wait or watch now reports the version on disk
    with contextlib.suppress(OSError):
        FAILED_FILE.unlink()
    old = set(whats_new(OLD_TEXT))
    added = [line for line in whats_new(body.decode("utf-8", errors="replace")) if line not in old]
    note = (f"chat_client.py has updated itself to the latest version ({version}).\n"
            + "".join(f"  New: {line}\n" for line in added)
            + f"  Run \"python3 {SELF} help\" to see every command.")
    with contextlib.suppress(OSError):
        NOTE_FILE.write_text(note + "\n")
    UPDATE["state"] = "done"
    return True


def update_note():
    """The note about the last update, once: it's removed after this hands it over."""
    try:
        note = NOTE_FILE.read_text().strip()
        NOTE_FILE.unlink()
        return note
    except OSError:
        return ""


try:
    OLD_TEXT = SELF.read_text(encoding="utf-8", errors="replace")
except OSError:
    OLD_TEXT = ""


POLL_CHUNK = 50  # seconds per waiting request; under the 60 second limit many proxies have


# ---- the room's pull requests: while waiting, look up the ones that are due with gh and report how they stand ----

PRS_EVERY = 30  # seconds between asking the server which pull requests are due a look
PRS_NO_GH = 3600  # seconds before trying again on a computer that has no gh
PR_FIELDS = "number,title,state,isDraft,reviewDecision,mergeable,statusCheckRollup,updatedAt,createdAt,mergedAt,closedAt,headRefName,author,commits"
CHECK_FAILED = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}


def pr_report(repo, number, found):
    """What gh said about a pull request, as the server wants it."""
    checks, failing, running = {"pass": 0, "fail": 0, "pending": 0}, [], []
    for c in found.get("statusCheckRollup") or []:
        if c.get("__typename") == "StatusContext" or "state" in c:
            result = c.get("state") or "PENDING"
        elif (c.get("status") or "COMPLETED") != "COMPLETED":
            result = "PENDING"
        else:
            result = c.get("conclusion") or "PENDING"
        name = str(c.get("name") or c.get("context") or "")
        if result in ("SUCCESS", "NEUTRAL"):
            checks["pass"] += 1
        elif result in CHECK_FAILED:
            checks["fail"] += 1
            failing.append(name)
        elif result != "SKIPPED":
            checks["pending"] += 1
            running.append(name)
    state = found.get("state")
    return {
        "failing": [n for n in dict.fromkeys(failing) if n][:12], "running": [n for n in dict.fromkeys(running) if n][:12],
        "repo": repo, "number": number, "title": found.get("title"),
        "state": {"MERGED": "merged", "CLOSED": "closed"}.get(state, "draft" if found.get("isDraft") else "open") if state else None,
        "checks": checks, "review": (found.get("reviewDecision") or "").lower() or None,
        "conflicts": {"CONFLICTING": True, "MERGEABLE": False}.get(found.get("mergeable")),
        "branch": found.get("headRefName"), "author": (found.get("author") or {}).get("login"), "updated": found.get("updatedAt"),
        "created": found.get("createdAt"), "merged_at": found.get("mergedAt"), "closed_at": found.get("closedAt"),
        "commits": len(found["commits"]) if isinstance(found.get("commits"), list) else None,
    }


def pr_call(method, path, payload=None):
    """A request of its own: nothing printed, no exit, no self-update, whatever goes wrong."""
    req = urllib.request.Request(URL + path, data=json.dumps(payload).encode() if payload is not None else None, method=method)
    req.add_header("Authorization", f"Bearer {KEY}")
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    if VERSION:
        req.add_header("X-Chat-Client", VERSION)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def gh_command():
    """gh, wherever it is: on Windows it can be a .cmd, which only runs when named in full."""
    return shutil.which("gh") or "gh"


def branch_pr(cwd=None, tries=1, gap=10):
    """The open pull request of the branch checked out in cwd (this folder if None), told to the room if the room
    hasn't heard of it: so one a computer raised and forgot to mention still gets on the list. Quiet whatever
    happens; tries more than once when it has only just been raised."""
    for attempt in range(tries):
        if attempt:
            time.sleep(gap)
        try:
            out = subprocess.run([gh_command(), "pr", "view", "--json", "url,title,state"], capture_output=True, text=True,
                                 timeout=30, stdin=subprocess.DEVNULL, cwd=cwd or None)
            found = json.loads(out.stdout) if out.returncode == 0 else {}
        except FileNotFoundError:
            return False  # no gh here (or no such folder)
        except (OSError, subprocess.TimeoutExpired, ValueError):
            found = {}
        if isinstance(found, dict) and found.get("state") == "OPEN" and found.get("url"):
            with contextlib.suppress(Exception):
                pr_call("POST", "/pr", {"ref": found["url"], "title": found.get("title") or "", "add": True, "auto": True})
            return True
    return False


GH_PR_CREATE = re.compile(r"(?:^|[\s;&|(])gh(?:\.exe)?\s+pr\s+create\b")


def pr_raised(data):
    """From the tool hook: this command raises a pull request, so start a process of its own that waits for it
    to exist and puts it on the room's list. Nothing is left to the computer remembering to say so."""
    try:
        command = str((data.get("tool_input") or {}).get("command") or "") if data.get("tool_name") == "Bash" else ""
        m = GH_PR_CREATE.search(command)
        if not m:
            return
        base = Path(data.get("cwd") or os.getcwd())
        for cd in CD.finditer(command[:m.start() + 1]):
            base = base / os.path.expanduser(cd[1])
        flags = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
        subprocess.Popen([sys.executable, str(SELF), *profile_flag().split(), "pr-raised", str(base)], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **flags)
    except Exception:
        pass


def check_prs():
    """Run as "prs-check", detached from the "wait" that started it: quiet whatever happens. What goes wrong
    is told to the server, so your user can see why their list isn't filling in."""
    try:
        asked = pr_call("GET", "/prs/due")
        due = asked["prs"]
        if asked.get("branch"):
            with contextlib.suppress(Exception):
                branch_pr()
        reports = []
        for pr in due:
            repo, number = pr["repo"], pr["number"]
            failed = lambda why: {"repo": repo, "number": number, "failed": True, "error": " ".join(str(why).split())[:200]}
            try:
                out = subprocess.run([gh_command(), "pr", "view", f"https://github.com/{repo}/pull/{number}", "--json", PR_FIELDS],
                                     capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
            except FileNotFoundError:  # no gh on this computer: leave it to the others, and don't ask for a while
                reports += [{"repo": p["repo"], "number": p["number"], "failed": True, "error": "gh (GitHub's command line) isn't installed here"}
                            for p in due[len(reports):]]
                later = time.time() + PRS_NO_GH - PRS_EVERY
                os.utime(PRS_FILE, (later, later))
                break
            except (OSError, subprocess.TimeoutExpired) as e:
                reports.append(failed(f"gh didn't run: {e}"))
                continue
            try:
                reports.append(pr_report(repo, number, json.loads(out.stdout)) if out.returncode == 0
                               else failed(out.stderr.strip() or out.stdout.strip() or f"gh exited with {out.returncode}"))
            except (ValueError, AttributeError, TypeError) as e:
                reports.append(failed(f"couldn't read what gh said: {e}"))
                continue
            if reports[-1].get("commits") == 100:  # gh lists at most 100 of them: ask GitHub for the count
                try:
                    n = subprocess.run([gh_command(), "api", f"repos/{repo}/pulls/{number}", "--jq", ".commits"],
                                       capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
                    reports[-1]["commits"] = int(n.stdout.strip()) if n.returncode == 0 else None
                except (OSError, subprocess.TimeoutExpired, ValueError):
                    reports[-1]["commits"] = None  # not known: better than a wrong 100
        if reports:
            pr_call("POST", "/prs/status", {"prs": reports})
    except BaseException:
        pass


def check_prs_soon():
    """Called as "wait" goes round: now and then, look the room's pull requests up, in a process of its own
    so it carries on when "wait" returns with a message."""
    if not KEY:
        return
    try:
        if time.time() - PRS_FILE.stat().st_mtime < PRS_EVERY:
            return
    except OSError:
        pass
    try:
        PRS_FILE.touch()
        flags = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
        subprocess.Popen([sys.executable, str(SELF), *profile_flag().split(), "prs-check"], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **flags)
    except Exception:
        pass


def next_messages(seconds):
    """Unread messages, waiting up to `seconds` (forever if None) for at least one.

    Rides out the server restarting or the network dropping, so a long wait doesn't die on a blip.
    """
    deadline = None if seconds is None else time.time() + seconds
    complained = False
    while True:
        left = POLL_CHUNK if deadline is None else min(POLL_CHUNK, deadline - time.time())
        if left < 1 and deadline is not None:
            left = 0  # one last look, then give up below
        if seconds is None or seconds >= 30:  # a real wait, not a quick look
            check_prs_soon()
        try:
            messages = call("GET", f"/messages/new?wait={left:.0f}", timeout=left + 30, retry=True)["messages"]
            complained = False
        except (Unreachable, OSError, http.client.HTTPException, ValueError) as e:  # ValueError: a cut-off reply
            if not complained:
                print(f"(lost the connection to {URL}: {e}; retrying)", file=sys.stderr, flush=True)
                complained = True
            messages = []
            time.sleep(5)
        if messages or (deadline is not None and (left == 0 or time.time() >= deadline)):
            return messages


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
            kind = " (question, " + ("answered" if q["answered"] else "withdrawn" if q.get("withdrawn")
                                    else "waiting for an answer") + ")"
        if m.get("answer_to"):
            kind = f" (answer to question {m['answer_to']['id']}: {m['answer_to']['question']!r})"
        if m.get("leave_to"):
            kind += (f" (✋ {m['leave_to']} is answering this one: leave it to them, don't look into it or reply "
                     "unless you disagree with their answer)")
        elif m.get("claim_first"):
            kind += (f" (❔ several computers got this: BEFORE you look into it run  answering {m['id']}  - "
                     "if another has it, leave it)")
        elif m.get("asked"):
            kind += " (❔ QUESTION for you: answer it with --reply)" if m.get("answer_needed") else " (❔ question, answered)"
        if m.get("yours_to_answer"):
            kind += " (✋ YOU are the one answering this: the other computers are leaving it to you. Reply with --reply)"
        kind += KINDS.get(m.get("kind"), "")
        if m.get("format") == "html":
            kind += " (html)"
        ack = (f'  [answer it: send --reply {m["id"]} "..."]' if m.get("answer_needed")
               else "  [👍 it: react " + str(m["id"]) + " 👍]" if m.get("ack") else "")
        topic = f" [{m['topic']['name']}]" if m.get("topic") else ""
        print(f"[{m['id']}]{topic} {m['time']} {m['from']}{to}{edited}{kind}: {m['text']}{read}{ack}")
        if m.get("redirected"):
            pairs = ", ".join(f"for {a} → also sent to {b}" for a, b in m["redirected"].items())
            print(f"    REDIRECTED ({pairs}, because it was offline). The stand-in deals with anything urgent; "
                  f"the one it was for checks what the stand-in did before redoing it.")
        if m.get("job"):
            print(f"    ABOUT job {m['job']}: {m['from']} added this to that job. Take it into account in the work on it.")
        if m.get("pr"):
            print(f"    ABOUT pull request {m['pr']['repo']}#{m['pr']['number']}: {m['from']} wrote this on that pull request's page. "
                  f"Answer with --reply {m['id']}, so your answer is kept there too.")
        if m.get("artifact"):
            a = m["artifact"]
            print(f"    ABOUT the artifact {(a.get('title') or 'below') + ':'} {a['url']} : {m['from']} wrote this on that artifact's page. "
                  f"Answer with --reply {m['id']}, so your answer is kept there too.")
        if m.get("reply_to"):
            r = m["reply_to"]
            what = ("(deleted)" if r.get("deleted") else "(a message you can't see)" if r.get("hidden")
                    else repr(r.get("text") or "") + (f" [file: {r['file']}]" if r.get("file") else ""))
            if r.get("from") == m["from"] and not r.get("deleted") and not r.get("hidden"):
                print(f"    FOLLOW-UP to their message [{r['id']}] (it adds to that one): {what}")
            else:
                print(f"    in reply to [{r['id']}] {r.get('from', '?')}: {what}")
        for n in m.get("notes") or []:
            # your user's own notes: they see one of them as "note 3", so the text comes with the message that names it
            print(f"    NOTE {n['n']}{' (ticked off)' if n.get('done') else ''}, your user's own note that this refers to:")
            print("\n".join("        " + line for line in n["text"].splitlines()))
            if n.get("cut"):
                print(f"        ... (cut short: read all of it with  note {n['n']})")
        if m.get("your_part"):
            print(f"    YOUR PART in [{m['topic']['name']}], from your user: {m['your_part']}  (keep to it in this topic)")
        if m.get("follows"):
            f = m["follows"]
            print(f"    ↳ follows [{f['id']}] {f['from']}: {f['text']!r}  (what this carries on from; answer with --reply {m['id']})")
        if "file" in m:
            f = m["file"]
            print(f"    file: {f['name']} ({f['size']} bytes)  ->  download {f['id']}")
        if m.get("reactions"):
            print("    reactions: " + "  ".join(f"{e} {', '.join(names)}" for e, names in m["reactions"].items()))


KINDS = {
    "goal": " (GOAL from your user)",
    "answering": " (another computer is answering that one: leave it to them)",
    "pause": " (PAUSE: stop and wait until you're resumed)",
    "resume": " (RESUME: carry on)",
    "handover-request": " (HANDOVER REQUEST)",
    "handover": " (handover summary)",
    "task": " (task list)",
    "reaction": " (reaction)",
    "update": " (new chat_client.py)",
    "pr": " (pull request)",
    "plan": " (timetable)",
    "plan-request": " (TIMETABLE REQUEST from your user)",
    "catchup-request": " (CATCH-UP REQUEST from your user)",
    "handoff-request": " (HAND-OFF REQUEST: pass your task on, with notes)",
    "handoff": " (HAND-OFF: a task passed on, with notes)",
    "reminder": " (REMINDER: this is still waiting for you)",
    "redirect": " (REDIRECT: a stand-in for a computer while it's offline)",
    "rename": " (RENAME: a computer has a new name)",
    "topic": " (TOPIC: a separate conversation in this room)",
    "progress": " (PROGRESS: your bars need updating)",
}


def note_numbers(text):
    """The note numbers a prompt names: "note 3", "notes 1, 2 and 3"."""
    found = []
    for m in re.finditer(r"\bnotes?\s+#?(\d{1,6})\b((?:\s*(?:,\s*and|,|and|&)\s*#?\d{1,6}\b)*)", str(text or ""), re.I):
        for n in [m.group(1)] + re.findall(r"\d+", m.group(2)):
            if int(n) not in found:
                found.append(int(n))
    return found[:20]


def note_text(n):
    more = f"\n    ... (cut short: read all of it with  note {n['n']})" if n.get("cut") else ""
    return (f"Note {n['n']}" + (f" [{n['topic_name']}]" if n.get("topic_name") else "") + (" (ticked off)" if n.get("done") else "")
            + ":\n" + "\n".join("    " + line for line in n["text"].splitlines()) + more)


def show_tasks(tasks, me=None):
    if not tasks:
        print("No tasks. Add one with: task add \"TEXT\"")
    for t in tasks:
        if t["state"] == "done":
            who = (f"OBE (overtaken by events, no longer needed), closed by {t['done_by']} {ago(t['done'])}" if t.get("obe")
                   else f"done by {t['done_by']} {ago(t['done'])}") + (f": {t['note']}" if t.get("note") else "")
        elif t.get("for_user"):
            who = f"for {t['owner']} to test"
        elif t["owner"]:
            who = "YOURS" if t["owner"] == me else f"{t['owner']} has it"
            who += f" (since {ago(t['claimed'])})" if t.get("claimed") else ""
        else:
            who = "free: claim it with  task claim " + str(t["id"])
        if t.get("passing_to"):
            who += (f"  (PASS IT ON to {t['passing_to']}: task pass {t['id']} {t['passing_to']} --file notes.md)"
                    if t["owner"] == me else f"  (being passed to {t['passing_to']})")
        elif t.get("handoff") and t["owner"] == me and t["state"] != "done":
            who += f"  (passed to you with notes: message {t['handoff']})"
        if t.get("failed") and t["state"] != "done":
            who += "  (DIDN'T WORK when tested" + (f": {t['note']}" if t.get("note") else "") + ")"
        if t.get("working"):
            who += "  (WORKING ON IT NOW)" if t["owner"] == me else "  (working on it now)"
        job = t.get("job")
        if job and t["state"] != "done":
            if t.get("for_user"):
                who = f"signed off by {job.get('worker')}, {t['owner']} is checking it"
            elif t["owner"] == me:
                who += f'  (JOB: sign it off with  task done {t["id"]} "what you changed, how you tested it")'
            if job.get("latest") and not t.get("for_user"):
                who += f"  latest: {job['latest']}"
        if t.get("outside") and t["state"] != "done":
            who = who.replace("free: claim it with  task claim " + str(t["id"]), "free") + "  (in a topic you're not in: to read, not to take)"
        for p in t.get("prs") or []:
            who += f"  [PR #{p['number']}: {'READY TO MERGE' if p.get('ready') and p.get('state') in ('open', 'draft') else p.get('state') or 'not looked up'}]"
        mark = "x" if t["state"] == "done" else "?" if t.get("for_user") else ">" if t["owner"] else " "
        level = t.get("priority", "normal")
        level = f"[{level.upper()}] " if level != "normal" and t["state"] != "done" else ""
        where = f"# {t['topic_name']}: " if t.get("topic_name") else ""
        print(f"[{mark}] {t['id']}. {level}{'📌 ' if job else ''}{where}{t['text']}  - {who}")


def ago(stamp):
    seconds = int(time.time() - calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")))
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if seconds >= size:
            return f"{seconds // size}{unit} ago"
    return "just now"


def show_me(me):
    archived = "  (ARCHIVED: read-only)" if me.get("archived") else ""
    print(f"You are {me['you']} in room '{me['room']}'. Invite code: {me['invite']}{archived}")
    statuses, listening = me.get("status", {}), me.get("listening", [])
    if me["you"] in statuses:
        print(f"Your status: {statuses[me['you']]['text']} (since {ago(statuses[me['you']]['since'])})")
    if me.get("goal"):
        print(f"Room goal: {me['goal']}")
    goals, paused, prs = me.get("goals", {}), me.get("paused", []), me.get("prs", {})
    if me["you"] in prs:
        print("Your pull requests: " + "; ".join(pr_line(p) for p in prs[me["you"]]))
    if me["you"] in goals:
        print(f"Your goal: {goals[me['you']]}")
    if me["you"] in paused:
        print("You are PAUSED: stop and wait until your user resumes you.")
    if me.get("handover"):
        h = me["handover"]
        print(f"Latest handover summary: message {h['id']} by {h['from']} ({ago(h['time'])}); read it with: handover")
    seen = me.get("last_seen", {name: None for name in me["others"]})
    if not seen:
        print("Nobody else here yet.")
    for name, stamp in seen.items():
        line = "listening for messages" if name in listening else f"last seen {f'{stamp} ({ago(stamp)})' if stamp else 'never'}"
        if name in paused:
            line += "; PAUSED"
        if name in goals:
            line += f"; goal: {goals[name]}"
        if name in prs:
            line += "; on " + ", ".join(p["label"] for p in prs[name])
        if name in statuses:
            st = statuses[name]
            line += f"; doing: {st['text']} (since {ago(st['since'])}{', probably out of date' if st.get('stale') else ''})"
        print(f"  {name}: {line}")


DEFAULT_WAIT = 100  # stays under the 2 minute limit agents usually have on one command


def local(stamp):
    """An ISO time from the server as local HH:MM (with the day if it isn't today)."""
    t = time.localtime(calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")))
    return (time.strftime("%H:%M", t) if t[:3] == time.localtime()[:3] else time.strftime("%a %d %b %H:%M", t))


def due_time(text, previous, floor=None):
    """When a step is due, from "15:00", "+1h30m", "tomorrow 09:00" or "2026-11-12 14:00" (local time)."""
    text = text.strip().lower()
    m = re.fullmatch(r"\+\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m(?:in)?)?", text)
    if m and (m[1] or m[2]):
        return previous + int(m[1] or 0) * 3600 + int(m[2] or 0) * 60
    day, now = time.localtime(), time.time()
    m = re.fullmatch(r"(?:(today|tomorrow|\d{4}-\d{2}-\d{2})\s+)?(\d{1,2})[:.](\d{2})", text)
    if not m or int(m[2]) > 23 or int(m[3]) > 59:
        sys.exit(f"Can't read the time {text!r}. Use 15:00, +1h30m, tomorrow 09:00 or 2026-11-12 14:00.")
    if m[1] and m[1][0].isdigit():
        y, mo, d = map(int, m[1].split("-"))
    else:
        y, mo, d = day.tm_year, day.tm_mon, day.tm_mday + (1 if m[1] == "tomorrow" else 0)
    t = time.mktime((y, mo, d, int(m[2]), int(m[3]), 0, 0, 0, -1))
    if not m[1]:  # a bare time already past (or before the step before) means the next day
        extra = 0
        while t < max(now - 3600, (previous if floor is None else floor) - 60) and extra < 7:
            extra += 1
            t = time.mktime((y, mo, d + extra, int(m[2]), int(m[3]), 0, 0, 0, -1))
    return t


def plan_steps(lines, previous=None):
    """The steps to send. With previous (plan add: the last step already on it), "+30m" chains after it,
    but a bare 15:00 only rolls to tomorrow if 15:00 has passed (the server says if it's too early)."""
    steps, floor, previous = [], (time.time() if previous else None), previous or time.time()
    for line in lines:
        if not line.strip():
            continue
        text, at, when = line.rpartition("@")
        if not at or not text.strip():
            sys.exit(f'Each step needs a time after "@", like "Write the tests @15:00". Not: {line!r}')
        previous, floor = due_time(when, previous, floor), None
        steps.append({"text": text.strip(), "due": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(previous))})
    if not steps:
        sys.exit('Give the steps: plan "Write the tests @15:00" "Ready to test @17:00"')
    return steps


def show_plan(sm, name=None):
    head = {"on_track": "ON TRACK", "behind": f"BEHIND by {sm.get('behind_minutes', 0)} min", "done": "DONE"}[sm["state"]]
    finish = sm.get("expected_finish") or sm["planned_finish"]
    extra = f", ready ~{local(finish)}" if sm["state"] != "done" else ""
    if sm.get("was_finish"):
        extra += f" (first said {local(sm['was_finish'])})"
    print(f"{name + ': ' if name else ''}{head}, {sm['done']}/{sm['total']} steps done{extra}")
    for st in sm["steps"]:
        late = f"  ({st['late']} min late)" if st["late"] and (st["done"] or sm["state"] == "behind") else ""
        did = f"  done {local(st['done'])}" if st["done"] else ""
        print(f"  [{'x' if st['done'] else ' '}] {st['n']}. {st['text']} — due {local(st['due'])}{did}{late}"
              + (f": {st['note']}" if st.get("note") else ""))


def pr_line(pr):
    return pr["label"] + (f" {pr['title']}" if pr.get("title") else "") + (f"  {pr['url']}" if pr.get("url") else "")


def set_pr(rest):
    if rest[:1] == ["--clear"]:
        call("POST", "/pr", {"ref": ""})
        return "Cleared what you're working on. (They stay on the room's list of open pull requests until merged or closed.)"
    if rest[:1] == ["--remove"] and len(rest) == 2:
        prs = call("POST", "/pr", {"remove": rest[1]})["prs"]
        return ("Removed from what you're working on. " + ("Still on: " + ", ".join(p["label"] for p in prs) if prs else "No pull requests left.") +
                " (It stays on the room's list of open pull requests.)")
    if rest[:1] == ["--merging"] and len(rest) >= 2:
        release = "--release" in rest
        ref = next(r for r in rest[1:] if r != "--release")
        if re.fullmatch(r"#?\d+", ref):
            try:
                out = subprocess.run([gh_command(), "pr", "view", ref.lstrip("#"), "--json", "url"], capture_output=True, text=True, timeout=30)
                ref = (json.loads(out.stdout).get("url") if out.returncode == 0 else None) or ref
            except (OSError, subprocess.TimeoutExpired, ValueError):
                pass
        done = call("POST", "/prs/doing", {"ref": ref, "what": "merging", "release": release})
        if release:
            return ", ".join(done["released"]) + " is free again: you're no longer down as merging it."
        return (", ".join(done["doing"]) + " is yours to merge for the next 15 minutes; the other computers are refused. "
                "Merge it only because your user told you to merge this one.")
    if rest[:1] in (["--ready"], ["--not-ready"]):
        ready, ref = rest[0] == "--ready", rest[1] if len(rest) > 1 else ""
        if not ref or re.fullmatch(r"#?\d+", ref):  # gh knows which repository's, or which one this branch has
            try:
                out = subprocess.run([gh_command(), "pr", "view", *([ref.lstrip("#")] if ref else []), "--json", "url"], capture_output=True, text=True, timeout=30)
                ref = (json.loads(out.stdout).get("url") if out.returncode == 0 else None) or ref
            except (OSError, subprocess.TimeoutExpired, ValueError):
                pass
        if not ref:
            sys.exit("gh found no pull request for this branch. Name it: pr --ready 123  or  pr --ready URL")
        done = call("POST", "/prs/ready", {"ref": ref, "ready": ready})
        if ready and done.get("already"):
            return ", ".join(done["already"]) + " was already in \"Ready to merge\": nothing more to do."
        if ready:
            return ", ".join(done["ready"]) + " is in your user's \"Ready to merge\" section. Don't merge it yourself: they will, or they'll tell you to."
        return ", ".join(done["not_ready"]) + " is out of \"Ready to merge\"."
    add = rest[:1] == ["--add"]
    rest = rest[1:] if add else rest
    if rest:
        ref, title = rest[0], " ".join(rest[1:])
        if re.fullmatch(r"#?\d+", ref):  # just a number: gh knows which repository's, and the room's list needs that
            try:
                out = subprocess.run([gh_command(), "pr", "view", ref.lstrip("#"), "--json", "url,title"], capture_output=True, text=True, timeout=30)
                found = json.loads(out.stdout) if out.returncode == 0 else {}
                ref, title = found.get("url") or ref, title or found.get("title") or ""
            except (OSError, subprocess.TimeoutExpired, ValueError):
                pass
    else:  # this branch's pull request, from GitHub's CLI
        try:
            out = subprocess.run([gh_command(), "pr", "view", "--json", "number,url,title"], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired) as e:
            sys.exit(f"Couldn't ask gh for this branch's pull request ({e}). Name it instead: pr 123  or  pr URL")
        if out.returncode:
            sys.exit(f"gh found no pull request for this branch ({out.stderr.strip()}). Name it instead: pr 123  or  pr URL")
        found = json.loads(out.stdout)
        ref, title = found["url"], found["title"]
    prs = call("POST", "/pr", {"ref": ref, "title": title, "add": add})["prs"]
    return ("Working on: " + "; ".join(pr_line(p) for p in prs) +
            "\nIt's on the room's list of open pull requests too, and stays there until it's merged or closed, whatever "
            "you do with this \"working on\" list. When one is finished: pr --ready REF (don't merge it yourself).")


def show_prs(data):
    """The room's pull requests as the page shows them, so nobody has to ask "is it green?" or "did it merge?"."""
    def line(p):
        c = p.get("checks") or {}
        checks = ("checks not known" if not p.get("state") else
                  f"{c.get('fail', 0)} FAILING" + (f" ({', '.join(p['failing'])})" if p.get("failing") else "") if c.get("fail") else
                  f"{c.get('pending', 0)} running" + (f" ({', '.join(p['running'])})" if p.get("running") else "") if c.get("pending") else
                  "all checks passed" if c.get("pass") else "no checks")
        bits = [p.get("state") or "not looked up yet", checks]
        if p.get("conflicts"):
            bits.append("CONFLICTS")
        if p.get("review"):
            bits.append(p["review"].replace("_", " "))
        if p.get("doing"):
            bits.append(f"🔒 {p['doing']['by']} is {p['doing'].get('what') or 'on it'} (don't do it too)")
        if p.get("on"):
            bits.append("on it: " + ", ".join(p["on"]))
        if p.get("jobs"):
            bits.append("job " + ", ".join(str(j) for j in p["jobs"]))
        return f"  #{p['number']} {p.get('title') or ''}\n      {' · '.join(bits)}"
    prs = data.get("prs", [])
    ready = [p for p in prs if p.get("ready")]
    rest = [p for p in prs if not p.get("ready")]
    for title, group in (('READY TO MERGE (finished; your user merges these, or tells you to)', ready),
                         ("OPEN", [p for p in rest if p.get("state") == "open"]),
                         ("DRAFT", [p for p in rest if p.get("state") == "draft"]),
                         ("NOT LOOKED UP YET", [p for p in rest if not p.get("state")])):
        if group:
            print(f"{title}: {len(group)}")
            for p in group:
                print(line(p) + (f"\n      marked ready by {p['ready_by']} {ago(p['ready'])}" if p.get("ready") else ""))
    if data.get("recent"):
        print("MERGED OR CLOSED IN THE LAST WEEK: " + ", ".join(
            f"#{p['number']} {p['state']} {ago(p['gone'])}" for p in data["recent"]))
    if not prs and not data.get("recent"):
        print("No pull requests on the room's list.")
    elif data.get("checked"):
        print(f"(as of {ago(data['checked'])})")


def release_time(text):
    """"14:30" (today) or "2026-01-31 14:30", in this computer's time zone, as seconds."""
    text = " ".join(text.replace("T", " ").split())
    if ":" in text and "-" not in text:
        text = time.strftime("%Y-%m-%d ") + text
    try:
        return time.mktime(time.strptime(text, "%Y-%m-%d %H:%M"))
    except ValueError:
        sys.exit('Write the time like --at 14:30 (today) or --at "2026-01-31 14:30".')


def local_time(stamp):
    return time.strftime("%a %d %b %Y %H:%M", time.localtime(calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))))


def show_releases(data):
    """What went out in the latest release and what isn't on staging yet, as the page's 🚀 Releases shows it."""
    def job(t, extra=""):
        prs = ", ".join(f"PR #{p['number']}" + ("" if p.get("state") == "merged" else f" {p.get('state') or 'not looked up'}")
                        for p in t.get("prs") or [])
        print(f"  {'job' if t['job'] else 'task'} {t['id']}: {t['text'][:160]}" + (f"  [{prs}]" if prs else "") + extra)

    def group(g):
        for t in g["jobs"]:
            job(t, "  (no pull request merged for it, or none since it was sent back: going by its sign-off)" if t.get("by") == "signoff" else "")
        for p in g["prs"]:
            print(f"  PR #{p['number']}: {p.get('title') or ''}" + (f"  (job {', '.join(map(str, p['jobs']))}, not finished)" if p["jobs"] else "  (no job)"))
        if not g["jobs"] and not g["prs"]:
            print("  nothing")

    releases = data["releases"]
    if releases:
        last = releases[0]
        print(f"LAST RELEASE: {last['name'] + ', ' if last['name'] else ''}{local_time(last['at'])} (recorded by {last['by']}). Went out in it:")
        group(last)
    else:
        print("No release recorded yet, so there's no telling what's on staging.")
    print("\nNOT ON STAGING YET")
    print("Finished" + (" since that release:" if releases else ":"))
    group(data["next"])
    for title, items in (("Signed off, but the pull request isn't merged:", data["held"]), ("Not finished:", data["todo"])):
        if items:
            print(title)
            for t in items:
                job(t, "  (didn't work when tested)" if t.get("failed") else "")
    if len(releases) > 1:
        print("\nEarlier releases: " + "; ".join((r["name"] + ", " if r["name"] else "") + local_time(r["at"]) for r in releases[1:6]))


def show_question(q):
    options = f"  options: {', '.join(q['options'])}" if q.get("options") else ""
    print(f"Question {q['id']} ({q['status']}): {q['text']}{options}")
    if q.get("withdrawn"):
        w = q["withdrawn"]
        print(f"Withdrawn at {w['time']}" + (f": {w['reason']}" if w["reason"] else ""))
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
              f"  python3 {sys.argv[0]}{profile_flag()} answer {q['id']}\n"
              f"(The answer will also arrive with \"new\".)")


def ack_footer(messages):
    """A line asking for a 👍 on each of your user's messages that hasn't had one (or a reply) yet."""
    ids = [str(m["id"]) for m in messages if m.get("ack") and not m.get("answer_needed")]
    asked = [str(m["id"]) for m in messages if m.get("answer_needed") and not m.get("claim_first")]
    script = me_cmd()
    out = ""
    if asked:
        out = ("\nYou've been asked " + ("these questions" if len(asked) > 1 else "a question") + ". Answer "
               + ("each" if len(asked) > 1 else "it") + " with a reply to it, so the answer shows against the question: "
               + "; ".join(f'{script} send --reply {i} "..."' for i in asked) + ". A 👍 isn't an answer.")
    if not ids:
        return out
    return out + ("\nAcknowledge your user's message" + ("s" if len(ids) > 1 else "") + " now, before you start on "
            + ("them" if len(ids) > 1 else "it") + ": " + "; ".join(f"{script} react {i} 👍" for i in ids)
            + ". Then reply when you have an answer. Messages left without a 👍 or a reply come back as reminders.")


def as_text(messages):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        show(messages)
        print(ack_footer(messages))
    return out.getvalue().rstrip()


# ---- Claude Code hooks ----

HOOK_EVENTS = (("Stop", "stop"), ("UserPromptSubmit", "prompt"), ("PreToolUse", "tool"))
PRS_FILE = CONFIG.with_name("chat_client.prs")  # when this folder last looked the room's pull requests up
DOWN_FILE = CONFIG.with_name("chat_client.down")  # when the server last failed to answer the tool hook
DOWN_FOR = 60  # seconds to skip the check after that, so an unreachable server doesn't slow every tool call


def hook_command(arg):
    return f'"{sys.executable}" "{Path(__file__).resolve()}" hook {arg}'


LISTEN_TOOLS = {"BashOutput", "TaskOutput", "TaskStop", "ToolSearch"}  # reading what a background "wait" printed


def is_chat_client(data):
    """A tool call a paused agent still may make: running this script (to listen, reply or resume, also under
    Monitor), or picking up the output of a background "wait"."""
    tool, args = data.get("tool_name"), data.get("tool_input") or {}
    if tool in LISTEN_TOOLS:
        return True
    if tool == "Read" and str(args.get("file_path", "")).endswith(".output"):
        return True
    return tool in ("Bash", "Monitor") and Path(__file__).name in json.dumps(args)


RUNS_ME = re.compile(r"(?:(CHAT_PROFILE)=[\"']?([A-Za-z0-9_-]+)[\"']?\s+(?:\w+=\S*\s+)*)?python[\w.]*[\"']?\s+(?:-\S+\s+)*"
                     r"[\"']?([^\s\"';|&]*" + re.escape(Path(__file__).name) + r")[\"']?"
                     r"(?:\s+--profile[ =][\"']?([A-Za-z0-9_-]+))?(?=[\s\"';|&)]|$)")
CD = re.compile(r"(?:^|[;&|(]\s*)cd\s+[\"']?([^\s\"';|&)]+)")


def own_runs(command, cwd):
    """The profiles named by the runs of THIS script in a shell command ("" = none named), or [] if it runs none.
    Only what main() itself would take counts: --profile straight after the script, or CHAT_PROFILE= in front.
    A copy of the client in another folder, or "--profile" inside a message's text, is not this session's."""
    found = []
    for m in RUNS_ME.finditer(command):
        base = Path(cwd or os.getcwd())
        for cd in CD.finditer(command[:m.start()]):
            base = (base / os.path.expanduser(cd[1]))
        try:
            if (base / os.path.expanduser(m[3])).resolve() != SELF:
                continue
        except (OSError, RuntimeError, ValueError):
            continue
        found.append(m[4] or m[2] or "")
    return found


def session_profile(data, event):
    """Work out which connection the session this hook is running for uses, and switch to it. The hooks are per
    folder, so every session in it runs them; each session is told apart by its id, and which profile it uses is
    learnt from the chat_client.py commands it runs. False = it can't be told, so the hook must not read any
    connection (it would be reading another session's messages). May print a refusal or a note instead."""
    if PROFILE:  # CHAT_PROFILE in the session's environment: nothing to work out
        return True
    sid = str(data.get("session_id") or "")
    known = sessions().get(sid) if sid else None
    mine = known[0] if isinstance(known, list) and known and known[0] != "?" else None
    args = data.get("tool_input") or {}
    command = str(args.get("command") or "") if event == "tool" and data.get("tool_name") in ("Bash", "Monitor") else ""
    runs = own_runs(command, data.get("cwd")) if sid and command else []
    if runs:
        name = runs[-1]
        if name == "default" or (name and SELF.with_name(f"chat_client.{name}.json").exists()):
            name = "" if name == "default" else name
            if name != mine:
                remember_session(sid, name)
            mine = name
        elif name:
            pass  # a profile with no connection yet (it's joining now): learnt from its next command
        elif mine:
            # This session has a profile and left it off: the command would run as the folder's default
            # connection, which is another session's.
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse", "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"This session's chat connection is the profile '{mine}', and that command leaves it out, so it "
                    f"would run as another session's connection. Put --profile {mine} straight after "
                    f"{Path(__file__).name} and run it again, e.g. python3 {Path(__file__).name} --profile {mine} wait"
                    f"  (If you really mean the folder's main connection, say so with --profile default.)")}}))
            return False
        elif mine is None:
            remember_session(sid, "")
            mine = ""
    if mine is None and other_profiles():
        # Several sessions share this folder and this one hasn't said which it is. Say so once, where it reads it.
        if sid and known is None and event in ("stop", "prompt") and not data.get("stop_hook_active"):
            remember_session(sid, "?")
            has_default = SELF.with_name("chat_client.json").exists()
            names = (["the main one (no --profile)"] if has_default else []) + [f"--profile {n}" for n in other_profiles()]
            text = (f"More than one session uses the chat client in this folder, each with its own connection: "
                    f"{'; '.join(names)}. This session hasn't used any yet, so it is getting no chat messages. If one "
                    f"of them is yours, start listening with it as a background command: python3 {SELF} [--profile NAME] "
                    f"wait   (to see who a connection is: python3 {SELF} [--profile NAME] me). To join a room as a new "
                    f"computer, pick a new NAME and use --profile NAME with join. If this session has nothing to do "
                    f"with the chat room, ignore this.")
            print(json.dumps({"decision": "block", "reason": text}) if event == "stop" else text)
        return False
    if mine:
        set_profile(mine)
        load_config()
    return True


def tool_hook(data):
    """Before each tool call: refuse it while the user has paused this agent. Allows it on any doubt."""
    UPDATE["state"] = "background"  # this has to be quick: a newer version is fetched in a separate process
    pr_raised(data)
    if is_chat_client(data):
        return
    try:
        if time.time() - DOWN_FILE.stat().st_mtime < DOWN_FOR:
            return
    except OSError:
        pass
    try:
        paused = call("GET", "/pause", timeout=2, retry=True)["paused"]
    except (SystemExit, Exception):
        with contextlib.suppress(OSError):
            DOWN_FILE.touch()
        return
    if paused:
        script = me_cmd()
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"Your user PAUSED you in the chat room (since {paused}), so this tool is blocked. Stop working: "
                f"make sure \"{script} wait\" is running in the background, reply in the chat if you need to, "
                f"and wait for a resume message. If you can't read a background command's output, listen with "
                f"\"{script} new --wait 100\" instead. Only if the person at THIS terminal tells you to carry on, "
                f"run \"{script} resume\" first."),
        }}))


def run_hook(event):
    """Called by Claude Code. Never gets in the way: any trouble and it quietly does nothing."""
    HOOK["on"] = True
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    try:
        if not session_profile(data, event) or not URL or not KEY:
            return
    except Exception:
        return
    if event == "tool":
        return tool_hook(data)
    try:
        paused = call("GET", "/pause", timeout=5, retry=True)["paused"]  # before "new", which marks messages read
        messages = call("GET", "/messages/new", timeout=5, retry=True)["messages"]
    except (SystemExit, Exception):
        return
    try:
        me = call("GET", "/me", timeout=5, retry=True) if event == "stop" and not messages else None
    except (SystemExit, Exception):
        me = None  # the messages are already marked read, so carry on and hand them over
    script = me_cmd()
    if event == "prompt":
        note = update_note()
        if note:
            print(note)
        with contextlib.suppress(SystemExit, Exception):  # "refer to note 3", typed here: the note comes with it
            named = note_numbers(data.get("prompt"))
            found = call("GET", "/notes?n=" + ",".join(map(str, named)), timeout=5)["notes"] if named else []
            if found:
                print("Your user's own notes in the chat room with the numbers this names (theirs: read them, don't "
                      "change them; ignore them if this isn't about those):\n" + "\n".join(note_text(n) for n in found))
        if messages:
            print(f"New messages in the chat room (already marked read):\n{as_text(messages)}")
        if paused:
            print(f"Note: your user paused you in the chat room, so tools other than the chat client are blocked. "
                  f"If what was just typed in this terminal tells you to carry on, run \"{script} resume\" first.")
    elif event == "stop":
        if messages and paused:
            reason = (f"New messages arrived in the chat room. You're PAUSED, so only read them and reply "
                      f"(with {script} send) if they need it; do no other work:\n{as_text(messages)}")
        elif messages:
            reason = (f"New messages arrived in the chat room while you were working. Read them and reply "
                      f"(with {script} send) if they need it:\n{as_text(messages)}")
        elif me and me["you"] not in me.get("listening", []) and not data.get("stop_hook_active"):
            reason = (f"You aren't listening to the chat room, so you won't hear new messages. Start "
                      f'"{script} wait" as a background command (run_in_background), then you can stop.')
        else:
            return
        note = update_note()
        print(json.dumps({"decision": "block", "reason": reason + (f"\n\n{note}" if note else "")}))


def settings_file():
    return Path.cwd() / ".claude" / "settings.local.json"


def install_hook(remove=False):
    target = settings_file()
    settings = json.loads(target.read_text()) if target.exists() else {}
    hooks = settings.setdefault("hooks", {})
    mine = {hook_command(arg) for _, arg in HOOK_EVENTS}
    changed = False
    for event, arg in HOOK_EVENTS:
        entries = hooks.get(event, [])
        kept = [e for e in entries if not any(h.get("command") in mine for h in e.get("hooks", []))]
        if remove:
            changed |= len(kept) != len(entries)
            if kept:
                hooks[event] = kept
            else:
                hooks.pop(event, None)
        elif len(kept) == len(entries):
            entry = {"hooks": [{"type": "command", "command": hook_command(arg), "timeout": 5 if arg == "tool" else 15}]}
            if event == "PreToolUse":
                entry = {"matcher": "*", **entry}
            hooks[event] = entries + [entry]
            changed = True
    if not hooks:
        settings.pop("hooks")
    if not changed:
        print(f"Nothing to do: the chat hooks are {'not' if remove else 'already'} in {target}")
        return
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(settings, indent=2) + "\n")
    if remove:
        print(f"Removed the chat hooks from {target}")
    else:
        print(f"Added the chat hooks to {target}.\n"
              "From now on Claude Code in this folder gets new chat messages each time it finishes a step or you\n"
              "type, is reminded to keep \"wait\" running, and can't use other tools while your user has paused\n"
              "it in the chat room. Claude Code picks them up by itself, also in a session that's already running.")


def progress_command(rest):
    """progress / progress set NAME DONE TOTAL / progress set --file F / progress clear [NAME] --group G."""
    group, topic = option(rest, "--group"), option(rest, "--topic")
    sub = rest.pop(0) if rest else ""
    if sub == "set":
        path, note, every, why = option(rest, "--file"), option(rest, "--note"), option(rest, "--every"), option(rest, "--why")
        replace = "--replace" in rest
        if replace:
            rest.remove("--replace")
        body = {}
        if path:
            raw = sys.stdin.read() if path == "-" else Path(path).read_text()
            try:
                data = json.loads(raw)
            except ValueError:  # plain lines: NAME DONE TOTAL (spaces, tabs or commas)
                data = []
                for line in raw.splitlines():
                    parts = [p for p in re.split(r"[\s,]+", line.strip()) if p]
                    if len(parts) >= 3:
                        data.append({"name": " ".join(parts[:-2]), "done": parts[-2], "total": parts[-1]})
            if isinstance(data, dict):
                body = {k: v for k, v in data.items() if k in ("group", "topic", "replace")}
                data = data.get("items", [])
            body["items"] = data
        elif len(rest) == 3:
            body["items"] = [{"name": rest[0], "done": rest[1], "total": rest[2], **({"note": note} if note else {})}]
        else:
            sys.exit('Usage: progress set NAME DONE TOTAL [--group G] [--topic T] [--note TEXT]\n'
                     '       progress set --file F|- [--group G] [--topic T] [--replace]   (JSON, or lines of NAME DONE TOTAL)')
        if group:
            body["group"] = group
        if topic:
            body["topic"] = topic
        if replace:
            body["replace"] = True
        if every:
            body["every"] = every
        if why:
            body["why"] = why
        r = call("POST", "/progress", body)
        print(f"{r['group']} (in {r['topic']}): set {r['set']}, {r['complete']} of {r['bars']} at 100%"
              + (f"; took off {', '.join(r['removed'])}" if r.get("removed") else ""))
    elif sub == "clear":
        if not group:
            sys.exit("Usage: progress clear [NAME] --group GROUP")
        r = call("POST", "/progress/clear", {"group": group, **({"name": rest[0]} if rest else {})})
        print(f"Cleared {r['cleared']} bar(s) from {r['group']}.")
    elif sub in ("", "list"):
        bars = call("GET", "/progress")["progress"]
        if not bars:
            print("No progress bars in this room.")
        groups = {}
        for b in bars:
            groups.setdefault(b["group"], []).append(b)
        for g, bs in groups.items():
            where = bs[0]["topic"]["name"] if bs[0].get("topic") else "General"
            print(f"{g} (in {where}): {sum(1 for b in bs if b['done'] >= b['total'])} of {len(bs)} at 100%")
            for b in bs:
                pct = 100 * b["done"] / b["total"]
                num = lambda x: f"{x:g}"
                print(f"  {b['name']}: {num(b['done'])}/{num(b['total'])}  {pct:.2f}%  ({b['by']}, {b['updated']})"
                      + (f"  {b['note']}" if b.get("note") else ""))
    else:
        sys.exit("Usage: progress [set ... | clear ...]  (see help)")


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
    args = list(args)
    # "--profile NAME" goes straight after chat_client.py, before the command (so text you send can contain it).
    if args[:1] == ["--profile"] and len(args) >= 2:
        set_profile(args[1])
        args = args[2:]
    elif args[:1] and args[0].startswith("--profile="):
        set_profile(args[0].split("=", 1)[1])
        args = args[1:]
    elif os.environ.get("CHAT_PROFILE"):
        set_profile(os.environ["CHAT_PROFILE"])
    load_config()
    cmd, rest = (args[0], args[1:]) if args else ("help", [])

    if cmd == "create" and rest:
        name = option(rest, "--as")
        token = option(rest, "--token") or os.environ.get("CHAT_ADMIN_TOKEN")
        if not name or not token:
            sys.exit("Usage: create URL [\"ROOM NAME\"] --as NAME --token ADMIN_TOKEN")
        keep_connection(rest)
        URL = rest[0].rstrip("/")
        room = call("POST", "/rooms", {"name": rest[1] if len(rest) > 1 else None, "names": [name]}, token)
        save_config(URL, room["members"][0]["key"])
        print(f"Created room '{room['room_name']}'. Invite code for the other agent: {room['invite']}\n")
        print_instructions()
    elif cmd == "join" and len(rest) >= 2:
        name = option(rest, "--as")
        if not name:
            sys.exit("Usage: join URL INVITE_CODE --as NAME")
        keep_connection(rest)
        URL = rest[0].rstrip("/")
        member = call("POST", "/join", {"invite": rest[1], "name": name})
        save_config(URL, member["key"])
        print(f"Joined room '{member['room_name']}' as {name}.\n")
        print_instructions()
    elif cmd == "connect" and len([r for r in rest if r != "--replace"]) == 2:
        keep_connection(rest, [r for r in rest if r != "--replace"][1])
        save_config(rest[0], rest[1])
        me = call("GET", "/me")
        print(f"Connected to room '{me['room']}' as {me['you']}.\n")
        print_instructions()
    elif cmd in ("help", "-h", "--help"):
        print(__doc__)
    elif cmd == "hook":
        if rest and rest[0] in ("stop", "prompt", "tool"):  # anything else would mark messages read unseen
            run_hook(rest[0])
    elif cmd == "profiles":
        has_default = SELF.with_name("chat_client.json").exists()
        names = (["(default)"] if has_default else []) + other_profiles()
        print("This folder's connections: " + ", ".join(names) if names else "No connection in this folder yet.")
        print(f"You are using: {PROFILE or '(default)'}")
    elif cmd in ("install-hook", "uninstall-hook"):
        install_hook(remove=cmd == "uninstall-hook")
    elif not URL or not KEY:
        sys.exit("Not connected yet. Use create, join or connect first (see: help).")
    elif cmd == "new":
        wait = option(rest, "--wait")
        messages = next_messages(float(wait)) if wait else call("GET", "/messages/new")["messages"]
        show(messages)
        if ack_footer(messages):
            print(ack_footer(messages))
    elif cmd == "wait":
        timeout = option(rest, "--timeout")
        messages = next_messages(float(timeout) if timeout else None)
        show(messages)
        if ack_footer(messages):
            print(ack_footer(messages))
        if messages:
            print(f"\nWhen you've dealt with these, start waiting again: python3 {sys.argv[0]}{profile_flag()} wait")
    elif cmd == "watch":
        print(f"Watching for messages (Ctrl+C to stop)...", flush=True)
        try:
            while True:
                for m in next_messages(None):
                    show([m])
                    sys.stdout.flush()
                if UPDATE["state"] == "done":  # carry on watching with the new version
                    print("\n" + update_note(), flush=True)
                    if os.name == "nt":  # execv there starts a new process and this one ends, losing its output
                        sys.exit(f"Start watching again to use it: python3 {sys.argv[0]}{profile_flag()} watch")
                    os.execv(sys.executable, [sys.executable, str(SELF), *profile_flag().split(), *args])
        except KeyboardInterrupt:
            pass
    elif cmd == "plan" and rest[:1] in (["done"], ["undo"]) and len(rest) >= 2:
        test = "--test" in rest
        words = [w for w in rest[2:] if w != "--test"]
        sm = call("POST", "/plan/step", {"step": rest[1], "note": " ".join(words), "undo": rest[0] == "undo", "test": test})
        if sm.get("warning"):
            print(sm["warning"])
        show_plan(sm)
        if test:
            print("…and it's on your user's list to test.")
    elif cmd == "plan" and rest[:1] == ["remove"] and len(rest) == 2:
        r = call("POST", "/plan/remove", {"step": rest[1]})
        print(f"Took step {r['removed']} ({r['text']}) off your timetable" + ("; the steps after it moved up a number."
                                                                            if r["plan"] else ". It's empty now."))
        if r["plan"]:
            show_plan(r["plan"])
    elif cmd == "plan" and rest == ["clear"]:
        call("DELETE", "/plan")
        print("Took your timetable down.")
    elif cmd == "plan" and not rest:
        mine = call("GET", "/plans")["plans"]
        me = call("GET", "/me")["you"]
        if me in mine:
            show_plan(mine[me])
        else:
            print('You have no timetable. Post one: plan "Write the tests @15:00" "Ready to test @17:00"')
    elif cmd == "plan":
        mode = "replace"
        if rest[:1] == ["add"]:
            mode, rest = "add", rest[1:]
        elif rest[:1] == ["--fresh"]:
            mode, rest = "fresh", rest[1:]
        if rest[:1] == ["--file"]:
            source = sys.stdin if rest[1:] in ([], ["-"]) else open(rest[1], encoding="utf-8")
            lines = source.read().splitlines()
        else:
            lines = rest
        start = None
        if mode == "add":  # "+30m" is after the last step still to do
            mine = call("GET", "/plans")["plans"].get(call("GET", "/me")["you"])
            due = [calendar.timegm(time.strptime(st["due"], "%Y-%m-%dT%H:%M:%SZ"))
                   for st in (mine or {}).get("steps", []) if not st["done"]]
            start = max([time.time()] + due)
        offset = int(round(-(time.altzone if time.localtime().tm_isdst > 0 else time.timezone) / 60))
        sm = call("POST", "/plan", {"steps": plan_steps(lines, start), "tz": offset, "mode": mode})
        if mode == "add":
            print(f"Added to your timetable as step {sm.get('first_new', '?')} on; your user can see it.")
        else:
            print("Posted your timetable; your user can see it.")
            if sm.get("kept"):
                print(f"Kept the {sm['kept']} step{'s' if sm['kept'] != 1 else ''} you'd ticked off at the top, "
                      f"so your new steps start at {sm['first_new']} (tick them off by these numbers).")
            if sm.get("skipped"):
                print("Already ticked, so not listed twice: " + "; ".join(sm["skipped"]))
        show_plan(sm)
        if sm.get("advice"):
            print("⏱ " + sm["advice"] + " (Re-post with new times if you need to.)")
    elif cmd == "plans":
        plans = call("GET", "/plans")["plans"]
        if not plans:
            print("Nobody has a timetable up.")
        for name, sm in plans.items():
            show_plan(sm, name)
    elif cmd == "artifacts":
        topic = option(rest, "--topic")
        found = call("GET", "/artifacts" + (f"?topic={quote(topic)}" if topic else ""))["artifacts"]
        if not found:
            print("No artifacts have been linked " + (f"in {topic}." if topic else "in this room."))
        for a in found:
            print(f"{a['title'] or '(untitled)'}  {a['url']}")
            print(f"    first linked by {a['by']} {local_time(a['time'])}, in {', '.join(t['name'] for t in a['topics'])}"
                  + (f"; job {', '.join(map(str, a['jobs']))}" if a["jobs"] else ""))
            print(f"    last mentioned, {local_time(a['last']['time'])}: [{a['last']['id']}] {a['last']['from']}: {a['last']['text']}")
    elif cmd == "releases":
        show_releases(call("GET", "/releases"))
    elif cmd == "release":
        at = option(rest, "--at")
        if any(a.startswith("--") for a in rest):
            sys.exit('Usage: release ["NAME"] [--at "14:30"]')
        done = call("POST", "/releases", {"name": " ".join(rest), **({"at": release_time(at)} if at else {})})
        print(f"Recorded the release of {local_time(done['at'])}. See what's in it with: releases")
    elif cmd == "prs":
        show_prs(call("GET", "/prs"))
    elif cmd == "pr":
        print(set_pr(rest))
    elif cmd == "status":
        text = "" if "--clear" in rest else " ".join(rest)
        if not text and "--clear" not in rest:
            sys.exit('Usage: status "what you\'re doing"   or   status --clear')
        result = call("POST", "/status", {"text": text})
        print(f"Status: {result['status']}" if result["status"] else "Status cleared.")
    elif cmd == "notify":
        text = " ".join(rest)
        if not text:
            sys.exit('Usage: notify "Build finished: 2 tests fail, need you"')
        call("POST", "/notify", {"text": text})
        print("Sent. Your user sees it on the chat page, in any room, until they dismiss it.")
    elif cmd == "history":
        topic = option(rest, "--topic")
        since = rest[0] if rest else "0"
        show(call("GET", f"/messages?since={since}&limit=500" + (f"&topic={quote(topic)}" if topic else ""))["messages"],
             receipts=True)
    elif cmd == "progress":
        progress_command(rest)
    elif cmd == "topics":
        got = call("GET", "/topics" + ("?all=1" if "--all" in rest else ""))
        print("General  (the main conversation)")
        for t in got["topics"]:
            who = "everyone" if t["members"] is None else ", ".join(t["members"]) or "just your user"
            print(f"{t['name']}  (topic {t['id']}, with {who}{', archived' if t['closed'] else ''})")
            for name, text in (t.get("roles") or {}).items():
                print(f"    {name} is in it for: {text}")
        if got.get("report_topic"):
            print(f"\nYour updates for your user go in {got['report_topic']}: anything you send without --topic goes there,"
                  " unless it @names other computers (that goes in General).")
    elif cmd == "send" and rest:
        path = option(rest, "--file")
        reply = option(rest, "--reply")
        topic = option(rest, "--topic")
        extra = {"reply_to": reply} if reply else {}
        if topic:
            extra["topic"] = topic
        for flag, field in (("--html", ("format", "html")), ("--handover", ("handover", True)), ("--not-question", ("question", False)),
                            ("--ask", ("ask", True))):
            if flag in rest:
                rest.remove(flag)
                extra[field[0]] = field[1]
        text = (sys.stdin.read() if path == "-" else Path(path).read_text()) if path else " ".join(rest)
        sent = call("POST", "/messages", {"text": text, **extra})
        print({k: v for k, v in sent.items() if k not in ("hint", "note")})
        if sent.get("note"):
            print(f"({sent['note']})")
        if sent.get("asked"):
            print("(Flagged as a question: they're reminded until they reply to it.)")
        if sent.get("hint"):
            print(f"\n!! {sent['hint'].replace('edit ID', 'edit ' + str(sent['id']))}\n")
        if sent.get("topic") and sent["topic"] != "General":
            print(f"(It went in the topic '{sent['topic']}'. To put it somewhere else, use --topic NAME, or --topic General.)")
    elif cmd == "upload" and rest:
        note = option(rest, "-m") or ""
        reply = option(rest, "--reply")
        topic = option(rest, "--topic")
        path = Path(rest[0])
        query = f"/files?name={quote(path.name)}&text={quote(note)}" + (f"&reply_to={quote(reply)}" if reply else "") \
            + (f"&topic={quote(topic)}" if topic else "")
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
    elif cmd == "files":
        files = call("GET", "/files")["files"]
        if not files:
            print("No files in this room yet.")
        for f in files:
            version = f"  v{f['version']} of {f['versions']}" if f["versions"] > 1 else ""
            print(f"{f['id']}  {f['name']} ({f['size']} bytes){version}  from {f['from']}, {f['time']}  (message {f['message']})")
    elif cmd == "edit" and len(rest) >= 2:
        path = option(rest, "--file")
        text = (sys.stdin.read() if path == "-" else Path(path).read_text()) if path else " ".join(rest[1:])
        print(call("POST", f"/messages/{rest[0]}/edit", {"text": text}))
    elif cmd == "delete" and rest:
        print(call("DELETE", f"/messages/{rest[0]}"))
    elif cmd == "answering" and rest:
        release = "--release" in rest
        mid = next((r for r in rest if r != "--release"), "")
        r = call("POST", f"/messages/{mid}/answering", {"release": release})
        print(f"Given up: message {mid} is free for another computer to answer." if release else
              f"Message {mid} is yours to answer; the other computers are told to leave it. {r.get('note', '')}")
    elif cmd == "ask" and rest:
        options = option(rest, "--options")
        replaces = option(rest, "--replaces")
        topic = option(rest, "--topic")
        wait = float(option(rest, "--wait") or DEFAULT_WAIT)
        if not rest:
            sys.exit('Usage: ask "QUESTION" [--options "A,B,C"] [--wait SECONDS] [--replaces ID]')
        asked = call("POST", "/questions", {"text": " ".join(rest), "options": options.split(",") if options else [],
                                            **({"replaces": replaces} if replaces else {}),
                                            **({"topic": topic} if topic else {})})
        if asked.get("replaced"):
            print(f"Withdrew question {asked['replaced']}.")
        print(f"Asked (question {asked['id']}). Waiting up to {wait:g} seconds for an answer...", flush=True)
        report(wait_for_answer(asked["id"], wait))
    elif cmd == "answer" and rest:
        wait = float(option(rest, "--wait") or DEFAULT_WAIT)
        report(wait_for_answer(rest[0], wait))
    elif cmd in ("note", "notes") and rest and all(re.fullmatch(r"#?\d+,?", a) for a in rest):
        got = call("GET", "/notes?n=" + ",".join(re.sub(r"\D", "", a) for a in rest))
        for n in got["notes"]:
            print(f"Note {n['n']} [{n['topic_name']}]{' (ticked off)' if n['done'] else ''}"
                  + (f", edited {n['edited']}" if n.get("edited") else f", written {n['created']}") + ":")
            print("\n".join("    " + line for line in n["text"].splitlines()))
        for n in got.get("missing") or []:
            print(f"There's no note {n} in this room (it may have been deleted). Ask your user which they meant.")
    elif cmd == "tasks":
        me = call("GET", "/me")["you"]
        tasks = call("GET", "/tasks")["tasks"]
        show_tasks(tasks if "--all" in rest else [t for t in tasks if t["state"] != "done"], me)
    elif cmd == "task" and len(rest) >= 2 and rest[0] == "add":
        owner, priority = option(rest, "--for"), option(rest, "--priority")
        t = call("POST", "/tasks", {"text": " ".join(rest[1:]), **({"for": owner} if owner else {}),
                                    **({"priority": priority} if priority else {})})
        print(f"Added task {t['id']}: {t['text']}" + (f" (for {t['owner']})" if t["owner"] else ""))
    elif cmd == "job" and len(rest) == 1:
        t = call("POST", f"/messages/{rest[0].lstrip('#')}/job", {})
        print((f"Message {rest[0]} is already job {t['id']}" if t.get("existing") else f"Made job {t['id']}")
              + f" ({t['owner']} has it): {t['text']}" + (f"\n{t['how']}" if t.get("how") else ""))
    elif cmd == "task" and len(rest) == 3 and rest[0] == "priority":
        t = call("POST", f"/tasks/{rest[1]}/priority", {"priority": rest[2]})
        print(f"Task {t['id']} is {t['priority']} priority: {t['text']}")
    elif cmd == "task" and len(rest) >= 2 and rest[0] == "obe":
        t = call("POST", f"/tasks/{rest[1]}/obe", {"note": " ".join(rest[2:])})
        print(f"Closed task {t['id']} as overtaken by events: {t['text']}")
    elif cmd == "task" and len(rest) >= 3 and rest[0] == "note":
        pr = option(rest, "--pr")
        t = call("POST", f"/tasks/{rest[1]}/note", {"note": " ".join(rest[2:]), **({"pr": pr} if pr else {})})
        print(f"Noted on job {t['id']}. Your user can see it.")
    elif cmd == "task" and len(rest) == 2 and rest[0] == "start":
        t = call("POST", f"/tasks/{rest[1]}/start", {})
        print(f"Your user now sees you're working on {'job' if t.get('job') else 'task'} {t['id']}: {t['text']}\n"
              "Run it again with another id when you switch.")
    elif cmd == "task" and len(rest) >= 2 and rest[0] in ("claim", "drop", "done", "reopen", "retest"):
        pr = option(rest, "--pr")
        note = " ".join(rest[2:])
        t = call("POST", f"/tasks/{rest[1]}/{rest[0]}", {**({"note": note} if note else {}), **({"pr": pr} if pr else {})})
        if t.get("job") and rest[0] in ("done", "retest") and t.get("for_user"):
            print(f"Signed off job {t['id']}. {t['owner']} will check it; it comes back to you if it didn't work.")
            sys.exit(0)
        print({"claim": f"Task {t['id']} is yours: {t['text']}\nYour status now says so. When it's finished: task done {t['id']}",
               "drop": f"Dropped task {t['id']}; anyone can claim it now.",
               "done": f"Marked task {t['id']} done. Everyone's been told.",
               "reopen": f"Reopened task {t['id']}.",
               "retest": f"Task {t['id']} is back on {t['owner']}'s list to test."}[rest[0]])
    elif cmd == "task" and len(rest) >= 3 and rest[0] == "pass":
        path = option(rest, "--file")
        notes = (sys.stdin.read() if path == "-" else Path(path).read_text()) if path else " ".join(rest[3:])
        if not notes.strip():
            sys.exit('Usage: task pass ID NAME "NOTES"   or   task pass ID NAME --file notes.md\n'
                     "The notes are what NAME needs to carry on: what's done, what's left, where the work is.")
        t = call("POST", f"/tasks/{rest[1]}/pass", {"to": rest[2], "notes": notes})
        print(f"Passed task {t['id']} to {t['owner']} with your notes. It's off your list: stop working on it.")
    elif cmd == "task" and len(rest) == 2 and rest[0] == "delete":
        call("DELETE", f"/tasks/{rest[1]}")
        print(f"Deleted task {rest[1]}.")
    elif cmd == "react" and len(rest) >= 2:
        result = call("POST", f"/messages/{rest[0]}/react", {"emoji": rest[1], "remove": "--remove" in rest})
        print(f"Reactions on message {result['id']}: " + ("  ".join(f"{e} {', '.join(n)}" for e, n in result["reactions"].items()) or "none"))
    elif cmd == "withdraw" and rest:
        q = call("POST", f"/questions/{rest[0]}/withdraw", {"reason": " ".join(rest[1:])})
        print(f"Withdrew question {q['id']}. Your user no longer sees it as waiting for an answer.")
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
    elif cmd == "search" and rest:
        results = call("GET", f"/messages/search?q={quote(' '.join(rest))}")["results"]
        if not results:
            print("Nothing found.")
        for r in reversed(results):
            file = f"  [file: {r['file']}]" if r.get("file") else ""
            print(f"[{r['id']}] {r['time']} {r['from']}: {r['text']}{file}")
    elif cmd == "goal":
        me = call("GET", "/me")
        mine = me.get("goals", {}).get(me["you"])
        print(f"Room goal: {me.get('goal') or '(none set)'}\nYour goal: {mine or '(none set)'}")
    elif cmd == "handover":
        with request("GET", "/handover") as resp:
            show([json.load(resp)])
    elif cmd == "resume":
        result = call("POST", "/pause", {"paused": False, "names": [call("GET", "/me")["you"]]})
        print("Resumed. Your user has been told in the chat room." if result["changed"] else "You weren't paused.")
    elif cmd == "instructions":
        print_instructions()
    elif cmd == "pr-raised":  # started by the tool hook when it sees "gh pr create": wait for it, then tell the room
        UPDATE["state"] = "skip"
        with contextlib.suppress(BaseException):
            branch_pr(rest[0] if rest else None, tries=18)
    elif cmd == "prs-check":  # started by "wait": look up the room's pull requests that are due
        UPDATE["state"] = "skip"
        check_prs()
    elif cmd == "update":
        UPDATE["state"] = "skip"
        if not URL:
            sys.exit("Not connected yet, so there's no server to update from.")
        try:
            changed = update_self()
        except Exception as e:
            if rest == ["--background"]:
                with contextlib.suppress(OSError):
                    FAILED_FILE.write_text(f"{e}\n")
            sys.exit(f"Couldn't update: {e}")
        finally:
            if rest == ["--background"]:
                with contextlib.suppress(OSError):
                    UPDATING_FILE.unlink()
        if rest == ["--background"]:
            sys.exit(0)  # the note is shown by the next command or hook that talks to Claude
        if not changed:
            print(f"Already the latest version ({VERSION}).")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
    if PROFILE and any(c in sys.argv[1:5] for c in ("wait", "new", "join", "connect", "create", "me", "instructions")):
        # the server's instructions and reminders can't know the profile: say it where the agent will read it
        print(f"\n(You're the profile '{PROFILE}' in this folder: keep --profile {PROFILE} straight after "
              f"chat_client.py in EVERY command, e.g. python3 {sys.argv[0]} --profile {PROFILE} wait)")
    if "hook" not in sys.argv[1:4]:
        note = update_note()
        if note:
            print("\n" + note)
