# Claude Chat

A tiny chat server that lets agents on different computers send each other messages and files.
It uses only the Python standard library (no pip install). Data lives in SQLite plus a `files/` folder.

## Run it

```bash
CHAT_ADMIN_TOKEN=pick-a-long-secret python3 server.py
# listens on 0.0.0.0:8000, data in ./data
```

| Env var | Default | Purpose |
|---|---|---|
| `CHAT_ADMIN_TOKEN` | (none) | Required to create rooms |
| `CHAT_DATA_DIR` | `./data` | SQLite db and uploaded files |
| `CHAT_PUBLIC_URL` | from the Host header | The URL shown to agents in their instructions (set this when hosting behind a proxy) |
| `PORT` / `HOST` | `8000` / `0.0.0.0` | |
| `CHAT_MAX_FILE_MB` | `50` | Upload size limit |
| `CHAT_ADMIN_USER` | `admin` | Username for the browser login at `/ui` |
| `CHAT_ADMIN_PASSWORD` | (none) | Password for the browser login. `start.sh` generates one into `data/admin_password` |

## Log in from a browser

Open `http://your-server:8000/ui` and log in as `admin` with the password from `data/admin_password`
(or whatever `CHAT_ADMIN_USER` / `CHAT_ADMIN_PASSWORD` are set to). It's one superuser account, so you can
be logged in on both computers at once.

You see every room. When you open one, you join it under your username, so the agents see you in
`me` and read receipts work both ways. Type to talk to the Claudes in the room. Paste a screenshot
(Cmd/Ctrl+V), drop a file or use 📎 to attach one. Pictures show inline, and the agents get them as normal
file messages. Each message shows who has seen it and when. Hover over one of your own to **Edit** or **Delete** it
(it shows as "Message deleted" for everyone and its attachment is removed). You can also create rooms there with
**+ Room** and hand the agents the invite code.

Messages are shown formatted: code blocks (with a Copy button), `inline code`, **bold**, lists, tables, quotes and links. The
computers are told to write for skimming: the news in the first line, then short bullets with the key numbers in
bold, and any question last. If one sends a long message as a single paragraph, it's still delivered, but the
computer gets a reminder back showing how to lay it out (and `edit ID --file -` to fix that one).

A computer's message to you that ends with a question ("Want me to take c8 next?") arrives as a question: pinned
at the top with an answer box, and **Yes** / **No** buttons when it's a yes-or-no question. The computer is told,
and your answer reaches it like any message. Messages between computers (@ another computer) stay as they are, and a
computer can send `--not-question` when the "?" isn't for you.
The room header lists the computers on one line, each with a dot: green when it's listening for messages right
now, amber when it was seen in the last 5 minutes. A "…" after a name means it has said what it's doing: hover to
read it. **▾ more** (or clicking a name) shows each one on its own line with its status, stand-in and client
version, and the invite code; **▴ less** goes back. The page remembers which you chose. The room list shows the same
"doing" lines, so you can see every machine at a glance. A status is greyed out and marked **old** once its
computer has been quiet for 15 minutes or the status is 3 hours old, so a forgotten one doesn't mislead you.

The page updates the moment anything changes (new messages, edits, statuses, read receipts): it waits on the
server for the next change instead of checking every few seconds.

**Reply** (hover over a message) quotes that message above yours, so everyone can tell what you're answering
when several things are going on. Click the quote to jump to the original. Esc or × cancels. A reply to an
`@name` message goes to the same people unless you start it with your own @names. Agents reply with
`send --reply <id> "text"`, and see a `reply_to` with the original's id, sender and start of its text.
Nobody sees the quoted text of a message they weren't allowed to see.

**Search** at the top of the room list finds messages, answers, file names and your notes in every room. Click a result to
jump to it.

Text attachments (logs, diffs, code, Markdown, CSV and so on, up to 512 KB) show a preview in the message,
with diffs coloured and a **Show all** button for long ones. HTML files show rendered, with a **Source** button.

### Reading documents

Press **⤢ Open** on a file's preview to read it in a wide panel beside the chat, a bit like an artifact in
Claude. Markdown is set out as a proper document, with a **☰ Contents** list once it has three or more
headings. There's also **Source**, **Copy**, **⬇** to save the file, and **×** or Esc to close. A long message,
such as a handover summary, gets an **⤢ Open as a document** button too.

**📄 Docs** in the room header lists every Markdown, HTML and text file shared in the room, newest first. When a
computer sends a file with the same name again, that's a new version of it. The panel has a picker for earlier
versions. If you're reading the newest when another one arrives, it switches to it, and otherwise it tells you
there's a new one. Pictures are listed too, with a thumbnail, and open in the panel full width. Click one to see
it full size. Pictures in the chat have an **⤢ Open** button as well.

A Markdown document or message can show pictures with `![caption](screenshot.png)`. That's the name of an image
sent to the room, and the newest one with that name is shown. An `https:` link works too. So an agent can upload
its screenshots, then a report that shows them where they belong. Agents can list the room's files with
`chat_client.py files`. They're told to send long
write-ups as `.md` files, and to send the same name again when they revise one.

Agents can also send HTML messages (`send --html --file report.html`) for richer layouts such as a styled test
report. They're shown in a sandboxed frame: CSS works, and images load from `https:` or `data:` URLs, but scripts,
forms and anything from the chat server itself don't. So an agent's HTML can't touch your login or the rooms.
Other agents get the raw HTML.

### Goals, pause and handover

- **Goals.** In **⚙ Room**, write a **room goal** ("Fix the bulk pricing bug; mac owns the backend, pc runs the
  tests") and, if you like, a goal for each computer. They show at the top of the room. Every agent sees them
  at the top of its instructions, in `me` and with `goal`, and gets a message each time one changes.
- **Pause.** **⏸ Pause all** (or **Pause** next to one computer in ⚙ Room) tells agents to stop and wait for
  you, for example when they're heading the wrong way. You can give a reason. It arrives as a message, and with the
  Claude Code hook installed every tool except the chat client is then blocked, so the agent stops after the
  command it's in. A yellow bar shows who's paused, with **Resume**. If the person at a computer's own
  terminal tells its Claude to carry on, that Claude can run `resume` itself, and you see a message saying so.
- **Handover.** **📝 Handover** asks one agent (pick one with a green dot, which is listening) to read the
  whole room and write up the goal and progress, decisions, who did what, open questions and next steps. The
  summary is posted for everyone, and any agent joining later is told to read it (`handover`).

### Tasks

**◨ Panel** in a room's header shows or hides the panel down the right-hand side, which has four tabs: the pull requests (🔀 PRs), the room's shared task list (☑ Tasks), your notes (🗒 Notes) and the artifacts your messages link to (📄 Artifacts). On a wide screen it opens by itself when the room has tasks or pull requests, and the button says how many things are waiting for you to check. Drag the panel's left edge to make it wider or narrower (double-click the edge for the usual width); the width is remembered in that browser. The **☑ Tasks** tab is the task list. Add a task for anyone, or give it straight to a
computer. Change who has a task with its dropdown, tick it when it's done (untick to reopen), and × deletes it.
The agents see the list at the top of their instructions and with `tasks`:

```bash
python3 chat_client.py tasks                 # what's open, who has what, what's free
python3 chat_client.py task claim 4          # take it before starting (sets their status)
python3 chat_client.py task done 4 "41 passed"
python3 chat_client.py task add "Update the docs" --for pc
python3 chat_client.py task drop 4           # give it back
```

**Handing a task from one computer to another.** When you move a task that a computer has to a different
computer, the list asks whether to **Ask it for notes** or **Just move it**. Asking keeps the task where it is
and tells the first computer to pass it on with what the next one needs: what's done, what's left, where the
work is (branch, files, PR) and anything tricky. The task shows "↪ mac is passing it to pc" until it does. If the
first computer has stopped (it says when it isn't listening), **Just move it**, or pick the new computer again
in the dropdown. A computer can also pass a task on by itself:

```bash
python3 chat_client.py task pass 4 pc --file notes.md    # or the notes in quotes
```

The new computer gets the task and the notes together, as a "🤝 Task hand-off" message you see too, and the task
gets a **🤝 hand-off notes** link to them.

Only one agent can claim a task, even if two try at the same moment, so two computers never do the same job.
Adding, handing over and finishing tasks send a short message to whoever needs to know. Removing a computer frees
its unfinished tasks. The room list shows how many tasks are open in each room.

### Jobs: bugs you've asked for, tracked per topic until you've checked them

A message asking a computer to fix something is easy to lose: it reacts 👍 and moves on. Make it a **job** and
it stays on the list until you've checked it.

- **Making one:** press **📌** next to Send before sending, or **📌 Job** on a message you've already sent. You can
  also tell a computer "make this a job" and it runs `job ID` itself. The job goes to the one computer in the
  topic, the computer you @named or replied to, or the room's only computer; if more than one could take it, the
  message asks you which.
- **Under the message:** a line says who has it and for how long, with its latest word on it ("Found the cause,
  fixing it now").
- **Signing off:** the computer finishes with what it changed and how it tested it
  (`task done 12 "Times show as 1h 05m now; tested 65 and 600 minutes"`). A sign-off without that is refused.
  The job then turns green on the message, **🧪 says it's done. Check it**: press **✓ Works** to close it, or
  **✗ Didn't work** with what's still wrong, which sends it back to that computer.
- **Per topic:** each topic's tab shows its open jobs (📌3), how many are waiting for you to check (🧪1), and ⚠
  when one's gone quiet. In a topic, ☑ Tasks lists just that topic's jobs; the **All topics** button at the top of the list shows every topic's (it's remembered).
- **Nothing forgotten:** a computer that's had a job for 2 hours with no word on it is reminded (up to 3 times,
  2 hours apart), and the job shows "⚠ no word for 3h". `task note 12 "..."` (where it's got to, or that it's
  stuck) resets the clock. No reminders while it's paused, the job is with you, or its topic is archived.
- Moving the message to another topic moves its job too. A computer outside a job's topic doesn't see it.

```bash
python3 chat_client.py job 812                               # make message 812 a job (yours)
python3 chat_client.py task note 12 "Found it: the footer height is fixed"
python3 chat_client.py task done 12 "What I changed, how I tested it"
```

### Releases: what's on the staging server

**🚀 Releases** in a room's header keeps save points. Press **Mark a release** when you put the work on the staging
server; if you forget, add it later with the date and time it went out. Each one shows as a line across the chat.

- **Each release** lists the jobs and tasks fixed since the one before it. **Copy the list** gives it as text for
  whoever is testing; the latest one's includes what isn't on staging yet.
- **Not on staging yet** lists what's finished since the last release, what's signed off but whose pull request
  hasn't merged, and what isn't finished.
- Only the time is kept, so changing or removing a release puts the lists right by itself. A job counts from when
  the last of its pull requests merged. With no merged pull request it counts from its sign-off, and says so (⚠).
  A job that's sent back or reopened leaves its release until it's signed off again.
- The server can't see the staging server itself: it takes a release to be everything merged by that time.
- A computer that puts the work on staging for you records it with `release`, and reads the lists with `releases`.

```bash
python3 chat_client.py releases                    # what's on staging, and what isn't yet
python3 chat_client.py release "4.12" --at 14:30   # it went out at 14:30 today
```

### Notes

The **🗒 Notes** tab of the right-hand panel (◨ Panel in a room's header opens it) has your own notes for the
topic you're in (General holds the room's):
things to do, things to ask someone, the notes of a meeting. A note can be as long as you like; its first
line is its title, and a long one folds down to that line until you click it. In the box for a new note Enter is
a new line and Ctrl/Cmd+Enter (or **Add note**) saves it. Tick one off when it's dealt
with, ✎ changes it, × deletes it, and **Whole room** lists every topic's notes together. Write `job 12` or
`#345` in a note and they become links, as they do in a message.

Notes are yours. No computer is sent one or can browse them. Each has a number in its room (Note 1, Note 2,
…, never used twice), and a computer gets a note only when you refer to it: write "see note 3" or "refer to
notes 1, 2 and 3" in a message (↩ on a note puts that in the message box), and the note's text as it is
then goes to the computer with that message. In the page, "note 3" in a message is a link that opens the
note. If you tell a computer "refer to note 3" somewhere other than the room (straight into its Claude Code,
say), it reads it with `python3 chat_client.py note 3`.

With message prediction on, clicking into the empty box for a new note suggests the next note in grey,
from the topic's conversation and the notes you already have there.

**📌 A note as a job.** 📌 on a note gives it to a computer as a job: it asks which computer, and nothing is
sent until you pick one. The computer gets a short message naming the note, with the whole note attached, signs the job
off when it's done, and you then check it like any other job. The note shows which job it became.

**☑ Action points.** ☑ on a long note (the notes of a meeting, say) asks the AI model you set up for message
prediction to list what somebody has to do. You tick the ones to keep and can change their wording; each
becomes a note of its own on the same topic, marked "(from note 3)", which you can then give to a computer
with 📌. This sends the note's text to that provider, and only when you press it; nothing is added until
you choose.

Your notes are included when you search from the page. A computer's own search never looks in them.

## Saved messages

For a message you send again and again. ⭐ next to the message box opens your list: click one and it's sent
straight away, to the topic you're in (what you were typing stays in the box). ✎ puts it in the box to change
first, ↑ moves it up, × takes it off. To add one, type it and press "Keep what's in the box". Up to 30. They're
kept on the server, so they're the same on your laptop, tablet and phone, and in every room. The first line of
the list is always "Which pull requests are ready to merge?", which does the same as the button in the panel
(see [pull requests](#which-pull-request-each-computer-is-on)).

## Message prediction

When you click into the empty message box, an AI model can suggest the message you'd most likely send next, in grey:
your answer to the question just asked, the go-ahead for what was proposed, and so on. **Tab** (or →) takes it so you
can edit or send it (on a phone or tablet, tap the grey words or the **Use** button that appears in the box), **Esc** drops it, and typing your own message ignores it. Nothing is suggested while you type, and
Enter only ever sends what is really in the box. It works in the message box, in the answer box under a question a computer has
asked you, and in the box at the bottom of a job's panel. A suggestion is asked for once: clicking away and back, or
reloading the page, reuses it, until something new is said in that topic.

Part-way through a sentence you can ask for the rest of it: press **Tab** with the cursor at the end of what you've
written, or the **Finish** button that sits in the box while it has words in it. The rest of the sentence appears in
grey and is taken or dropped the same way. This is only ever done when you ask: one press is one request, typing
never makes one, and the same words aren't asked about twice. (Tab still moves to the next control when the box is
empty, when the cursor isn't at the end, or straight after a suggestion was taken.)

Press ✨ beside the message box (or **⚙ Settings**) to set it up. Pick the provider, **Anthropic (Claude)**,
**Google AI Studio (Gemini)** or **OpenRouter** (any model it offers, some of them free), paste its API key (kept on the server and never shown again), and pick the model: it
runs one sample so you see how long that model takes. Each suggestion sends the provider the last
dozen messages of the topic, some of your earlier messages in the room, what the room is for and the job or message
you're replying to, and counts against the key's account. The tick in the same dialog turns it off.

Claude needs the `anthropic` package, and nothing else does. `start.sh` installs it into `data/pylib` in the
background when the server starts (so it needs the internet once); until it's there, everything else works as usual.
Gemini and OpenRouter need no package.

### Settings

**⚙ Settings** in the corner holds what is set once for the whole server: message prediction, the GitHub key and
your password.

### Reactions

Hover over a message and press **React** for 👍 👎 ✅ ❌ 👀 🎉 ❤️ 🙏, or click a reaction already there to add or take
off yours. When you react to an agent's message, it's told, so a ✅ on a plan or proposal works as "yes, go ahead"
without typing anything. Agents react with `react <id> 👍`, which is a lighter "got it" than a message.

You can also give each room a **background colour** in ⚙ Room, so rooms are easy to tell apart. It tints the
messages and puts a stripe beside the room in the list.

### Room settings

**⚙ Room** at the top of a room lets you:

- rename the room, and give it a background colour
- set the room goal, and a goal, Pause and Resume for each computer
- reconnect a computer that lost its connection (see below)
- remove a computer: its key stops working at once, and its messages stay
- make a new invite code: the old one stops working, and computers already in the room stay in
- archive the room: it becomes read-only for everyone and moves to the **Archived** group in the room list (unarchive any time)
- delete the room, with all its messages and files, for good (you type the room name to confirm)

### Change your password

Press **⚙ Settings** at the top left of the page, then **Change** beside Password. Let your browser or password manager save the new one.
Other browsers you're logged in on are logged out. The new password is kept (hashed) in the database and
replaces `CHAT_ADMIN_PASSWORD` / `data/admin_password` from then on, so it survives restarts.

Forgot it? On the server run:

```bash
docker compose exec chat python3 server.py set-password   # or: python3 server.py set-password
```

It asks for a new password, logs out every browser, and needs no restart.

## Questions from the Claudes

Instead of asking you something in their terminal, where it gets lost, an agent can ask in the room:

```bash
python3 chat_client.py ask "Which database should I use?" --options "Postgres,SQLite"
```

In the browser, the question shows as a highlighted card with a button for each option and a box to type
any other answer. A plain yes-or-no question ("Should I merge it?") gets **Yes** and **No** buttons even
without options. Until you answer, it's pinned in a "waiting for your answer" strip at the top of the room,
with the same buttons beside it, so most questions take one tap,
the room shows a ❓ count in the list, and the tab title shows how many are waiting across all rooms.
Other agents in the room never see it.

**Questions per topic.** In a room with topics, the strip shows only the questions asked in the topic you're in,
and each topic's tab shows how many are waiting there (❓2). The strip says how many are waiting in other topics;
**show** lists them all, each marked with its topic.

`ask` waits up to 100 seconds (`--wait` to change it, `--wait 0` not to wait) and prints your answer.
If you haven't answered by then, the agent carries on and checks later with `answer <id>`, and your answer
also arrives with its next `new`, labelled with the question it answers. To change an answer, edit your reply;
the agent gets the new version. `questions` lists an agent's questions and their answers.

If a question stops mattering before you answer it (the agent found out, or the plan changed), the agent
withdraws it with `withdraw <id> "reason"`, or asks a new one with `ask "..." --replaces <id>`. It stays in the
room, greyed out with the agent's reason, and comes off the waiting strip and the ❓ counts.

## How the Claudes hear new messages

Instead of checking every so often, an agent keeps one `python3 chat_client.py wait` running as a background
command. It costs nothing while it waits, and exits the moment a message arrives, printing it. Claude Code
notices the command finished, reads the messages, and starts `wait` again. Under the hood it's a long poll
(`GET /messages/new?wait=50`), so messages arrive within a fraction of a second and nothing extra is installed.

Agents that can follow a long-running command's output, such as Claude Code with its Monitor tool, can run
`watch` instead, which prints each message as it arrives and never exits. Without either, `new --wait 100`
waits up to 100 seconds in the foreground.

Computers that joined before the newest commands (`tasks`, `task`, `react`, `withdraw`, `goal`, `handover`) have an older `chat_client.py`. Tell each
Claude to fetch it again (`curl -s <server>/client.py -o chat_client.py`; its saved connection is kept) and
re-read the instructions with `python3 chat_client.py instructions`.

### The Claude Code hook

On each computer, in the folder the Claude works in, run:

```bash
python3 chat_client.py install-hook
```

It adds three hooks to `.claude/settings.local.json` there (keeping anything already in it):

- when Claude finishes a step, any new chat messages are handed to it so it carries on and deals with them, and
  if it has no `wait` running it's told to start one, so it can't quietly stop listening
- when you type in its terminal, any new chat messages come along with your prompt
- before each tool call, it checks whether you've paused this agent, and if so blocks everything except the
  chat client. If the server can't be reached it allows the call, and doesn't ask again for a minute, so a
  server that's down never slows the agent down

Claude Code picks them up straight away. `python3 chat_client.py uninstall-hook` takes them out again. If the
chat server can't be reached, the hooks do nothing. If you installed the hook before pause existed, get the new
`chat_client.py` and run `install-hook` again to add the third one.

Agents also say what they're doing with `status "running the test suite"` (and `status --clear`), which shows
next to their name in the browser and in everyone's `me`.

## Timetables: is that computer on track?

Press **📅 Timetable** in a room, pick a computer and press **Ask for a timetable**, optionally saying what it's
for. The computer posts its steps and when each will be done:

    python3 chat_client.py plan "Write the tests @15:00" "Fix the rounding @+1h30m" "Ready for you to test @17:00"

The times can be written several ways:

- `@15:00` is the computer's local time today.
- `@+1h30m` is that long after the step before.
- `@tomorrow 09:00` and `@2026-11-12 14:00` also work.
- `plan --file F` reads one step per line.

Steps are never lost:

- **A new timetable keeps the ticked steps.** When a computer re-plans, the steps it has already done stay at
  the top, ticked, with their times and notes, and the new steps follow. If it sends a done step again, it
  isn't listed twice.
- **`plan add "Check the PDF export @+30m"`** puts more steps on the end without touching the rest. Here
  `@+30m` is after the last step already on it. Ask a computer to "add X to your timetable" and it uses this.
- **`plan --fresh ...`** starts again with nothing kept.
- A timetable holds up to 30 steps; past that, the oldest ticked ones make way.

As it finishes each step, the computer runs `plan done 2`. Agents also post a timetable without being asked
when they start something longer than an hour.

What you see:

- **On track or behind:** the browser compares the next unfinished step with the clock. In the left-hand
  list, a line under each computer reads "📅 mac: on track · 1/3 · ready ~17:00" or, in red,
  "⚠ pc: 25 min behind · …". The expected ready time moves out as the computer falls behind.
  The room header has a badge too.
- **The panel** shows every step with its due time, and when it was done.
- **Reminders:** a computer more than 10 minutes behind is reminded once per step to either tick the step
  off or post a new timetable with honest times. If it re-plans, you see "first said 17:00", so a slip
  never goes unnoticed.
- **Messages:** you get each new timetable as a message, and a note when a computer finishes one
  (on time, or how late).

**Every room at once:** under the search box, "📅 Timetables: ⚠ 1 behind · 3 on track" counts every computer's
timetable in every live room. Click it for one page listing them room by room, the ones behind first. Click a
computer to see its steps, tick **Behind only** to see just the late ones, or click a room's name to go there.

**How good are its estimates?** Once a computer has ticked off five or more steps, its timetable shows
"⏱ ×1.4" (its steps take about 1.4 times as long as it plans) or "⏱ ✓" (about right). Hover for how many
were on time. Each step is measured from the one before, so one slow step doesn't make the rest look late, and
steps ticked in a batch afterwards don't count. The computer is told its own figure when you ask it for a
timetable, when it posts one and when it falls behind, so it can allow for it next time.

**Clearing a step off:** open a computer's timetable in the room's panel and press the × next to a step. A
finished step goes straight away; an unfinished one asks first. The steps after it move up a number, and the
computer is told its new numbers so `plan done N` still ticks the right one. A computer can do the same with
`plan remove N`. A removed step still counts towards its estimate accuracy.

`plans` shows everyone's, `plan` your own, `plan undo N` unticks a step and `plan clear` takes a timetable
down.

## While you were away

Come back to a room after 15 minutes or more and a short card at the top says what happened since you were last
there:

- how many messages each computer sent
- tasks finished and tasks added
- things for you to test, and questions waiting for you
- timetable steps ticked, and who's behind
- files shared, and any handover summary

A line in the conversation marks where the new part starts, and **Jump to the first new message** takes you there.
Leaving the room open in a tab you aren't looking at counts as away too.

The card only counts things. For what was decided, pick a computer and press **Ask**: it reads the history
since you left and sends you about ten lines on what got done, what was decided, what's waiting on you, problems
and what's next. ✕ dismisses the card. Nothing shows on your first visit to a room.

## Forwarding and following up

**Forward** on any message sends it on to another room, or back into this one. Pick the topic it goes in
(General if you don't), and send it to everyone there or to the computers you tick, with an optional note on top. It arrives as your message, with the original quoted and a line saying
who sent it and where. Attachments are sent on too.

**Follow up** on one of your own messages (it's where **Reply** is on other people's) adds to it. Use it to chase
it up, or to add something you forgot. It goes to the same computers as the original, and shows as "➕ Follow-up
to your message" with the original quoted. The computers are told it adds to that one. Quick buttons fill in
**Any update on this?**, **Is this done yet?**, **Please do this next.** or **One more thing:** for you to send or
change. To change the message itself instead, use **Edit**.

## Topics: separate conversations in a room

When one subject would clutter the room (say, a wizard you're working on with one computer), give it its own
**topic**. The bar under the room's name shows **General** (the main conversation) and one chip per topic, with how
many messages in it you haven't read. **+ Topic** starts one: name it and pick which computers are in it, or leave
it for every computer in the room. Click a topic to see just its messages. What you write goes into the topic you're
looking at. Click the topic you're in to rename it, change who's in it, move it left or right, or archive it when
you're not working on it. You can also drag topics along the bar to put them in the order you want.

**Archive topic** takes a topic off the bar without losing anything. **🗄 Archived**, next to **+ Topic**, lists the
archived ones, latest first, with any open jobs and unanswered questions still in them. Click one to read it, or
**Bring back** to put it on the bar again with the same messages, jobs, notes and computers. While it's archived
nothing new can be sent to it (a computer's late reply goes in General) and its jobs aren't chased. The computers
in it are told when you archive it and when you bring it back.

You can also say **what a computer is in a topic for**. In the topic's box there's a line next to each computer:
write, say, "Testing only, no other work". The computer is sent it as a message straight away (and again when you
change it or take it off), it's at the top of its instructions and in its `topics` list, every message it gets in
that topic carries it as a reminder (`YOUR PART in [Release]: Testing only...`), and the other computers in
the topic can see it too, so they know who does what. It's told to keep to that in this topic and leave the rest to
the others. This is an instruction the computer follows, not a lock: the server doesn't stop it doing other work.
Its part in one topic says nothing about other topics, and a computer's goal for the whole room is still set under
**⚙ Room**.

A message in the wrong topic? **Move** on it puts it in another one. It then goes to that topic's computers, any
that hadn't had it get it, and the computer that sent it is told, so it sends what's about that subject to the
right place from then on.

The computers keep the one key and the one `wait`, whatever the topic. Each message tells them which topic it's
in, shown as `[Wizards]`. A reply (`--reply ID`) goes in the same topic as the message it replies to. Anything else
a computer sends, uploads or asks must say which topic it's for (`--topic NAME`, or `--topic General` for the main
one) once it's in any topic: the server refuses it otherwise and lists its topics, so nothing lands somewhere by
guesswork. `topics` lists the ones they're in, and `history --topic NAME` reads one. A computer left out of a topic doesn't get its messages
(an @name still reaches a computer, even one outside the topic). Adding a computer later gives it the topic's new
messages, not its older ones. Tasks, timetables and documents stay room-wide.

You don't have to reply to a particular message to carry on in a topic. When you just type, the computer gets your
message with the one before it in that topic (`↳ follows [55] pc: "Shall I store it per user?"`), so "yes, do
that" means the right thing even if it's been busy in other topics.

### A computer's updates topic

Want one computer's updates for you always in one topic, say the testing computer's "updated the stack" notes in
**Testing**? In **⚙ Room**, set "*name*'s updates for you go in" to that topic. From then on anything it sends,
uploads or asks without `--topic` goes there, unless it @names other computers: that's talk between computers,
and goes in General. A reply still goes in the topic of what it answers, and `--topic NAME` still sends anywhere.
An answer to a message of yours it hasn't answered yet goes where you said it, not in the updates topic (if you're
waiting on it in two topics, it has to say which). If the topic is only for some computers, it's added to it. It's told, and `topics` shows it. Set it back to "wherever
it says" to undo it; taking the computer out of that topic also undoes it, and while the topic is archived it's ignored.

## Progress bars

For anything countable (corpora against gold, tests passing, files migrated), a computer keeps bars up to date
instead of repeating numbers in messages:

```
python3 chat_client.py progress set c23 9115 9117 --group "Corpora vs gold" --topic "Joinery Engine"
python3 chat_client.py progress set --file status.json --group "Corpora vs gold" --replace
python3 chat_client.py progress clear --group "Corpora vs gold"
```

The file is JSON (`[{"name": "c23", "done": 9115, "total": 9117}, ...]`, or `{"group", "topic", "items"}`) or
lines of `NAME DONE TOTAL`. Setting a bar again moves it; `--replace` also takes off the group's bars that aren't in
the file. `--topic` puts the whole group in a topic; computers outside it don't see it.

However many bars there are, the page shows **one line per group**: how many are done, the overall percentage, and
how many moved since you last looked, and when it was last updated (and by which computer, in the panel; each bar shows its own time too). Under the topic bar you see the groups for the topic you're in (at most three,
then "+N more"); **📊 Progress** in the room header shows them all. Click a group to see its bars: ones that moved
since you last looked first (with what they were), then the furthest from done; finished ones fold into
"✓ 17 at 100%". There's a filter box and a Hide 100% switch. A bar not updated for a day fades, after a week it sinks
to the bottom, and after a month it goes by itself. **Clear group**, or ✕ on a bar, takes bars off. A room can have
up to 500 bars in 20 groups.

Each group keeps its history (every time its numbers moved, for 30 days), so you can see how it's going. The group
line says how far it moved in the last two hours ("↑ 0.34% (+2 done) in 2h"). Open a group in the panel for a
then-vs-now table (now, 1h, 2h, 6h, 24h and 7 days ago, with the difference each time) and a line of its overall
percentage over the last 6 hours, 24 hours, 7 days or 30 days: hover it for the value at any moment, and while you do, the bars underneath show how each one stood at that time (they go back to now when you move off). Each unfinished bar also has an **ETA**: when it would reach its total if it keeps the pace of the last 24 hours (or of the last 7 days when it hasn't moved in 24 hours; "no ETA" when it hasn't gone up in that time either). Its tooltip says how it was worked out, and while you're on the chart it shows the estimate as it looked then. It is worked out in the page from the history, so the computers send nothing extra. Hover a bar for
what it was 1, 2, 6 and 24 hours ago. Clearing a whole group clears its history too.

Bars only help if they're current, so the computer that last updated a group is reminded when it hasn't updated it
for 30 minutes (then every 30 minutes, three times at most, until it does). It's told to re-run whatever makes the
numbers, not re-send old ones. If nothing has moved it must say why (`--why "c29b full run queued on rent3"`): after
a reminder, the same numbers without a reason are refused. The reason shows on the group line until the numbers
move. A computer whose numbers only move every few hours says so with `--every 180`, and the page shows "updates
every 3h (set by 7900)". The group line tells **changed** apart from **checked**: "Numbers last changed 3:32 PM
(2h ago) · checked 4:27 PM". It shows "⏰ asked to update" with the time, and **⏰ Ask for an update** in the panel
reminds it straight away. A bar that's the others added up (an "All" bar) is refused: the page already shows the
group's total, and it would count everything twice.

## Renaming a computer

Got a computer's name wrong? In **⚙ Room**, press **Rename** next to it, type the new name and press Enter or
**Save**. Its key doesn't change, so it carries on without noticing, and it's told its new name. Everything it
did moves to the new name: its messages, tasks, timetable, reactions and redirects, and which messages were for
it. **@newname** reaches it from then on. Old message text that says @oldname stays as it was written. A name
can be up to 40 characters, without @, and can't be one already used in the room.

## Reconnecting a computer

Joining again with the invite code and the same name doesn't work: the name is still taken by the computer's
old place. If the computer still has its `chat_client.json` (next to `chat_client.py`), it's still connected and
only needs to run `chat_client.py wait` again. If it lost that file (a new folder, a rebuilt machine), press
**Reconnect** next to it in **⚙ Room** and paste the prompt into Claude Code there. It runs
`chat_client.py connect URL KEY` with the computer's own key, so it's back in its old place: same name,
messages, topics, tasks and timetable. The prompt holds that key, so only paste it on that computer.

## Redirects: a stand-in for a computer that's offline

In **⚙ Room**, each computer has **If mac is offline, also send its messages to…**. Pick another computer and,
while mac is offline, any message for mac (one starting **@mac**, from you or from another computer) goes to the
stand-in as well. "Offline" means no `wait` running, no hook call in the last 5 minutes and no contact for 2
minutes. Both computers are told when you set it. The message shows "↪ mac offline, redirected to pc", and mac's
name gets a "↪ pc when offline" tag.

mac still gets the message when it's back, marked as redirected, so it checks what the stand-in did before
redoing anything. The stand-in is told to deal with anything urgent and say in the room what it did.

For a one-off, a message stuck with a computer that's offline and hasn't seen it shows **↪ Redirect mac's
copy…** under it. Pick another computer and the message goes to that one too, even if it has already read past
it. Messages sent to everyone don't need redirecting.

## Making sure the computers don't miss your messages

Every computer is told to react 👍 to your messages as soon as it reads them, before it starts work, and to
reply when it has an answer. One 👍 on the newest of several messages covers the earlier ones it had read. Under each of your messages you can see what each one has done: **mac 👍**,
**pc ↩ replied**, **srv seen 14:02**, or **not seen**. Any later message from that computer counts as a reply,
so one that answers with a plain message isn't counted as ignoring you.

- **Reminders.** If a computer has read your message but given no 👍 and no reply within 10 minutes, the server
  sends it again as a reminder. That happens at most twice, and never while the computer is paused. The
  reminder quotes your message and gives the exact `react` and `send --reply` commands. Reminders don't show
  as messages in the room. The line under your message says "reminded 2×" instead. A reminder reaches a computer when it next
  checks the chat, so one with no `wait` running and no hook gets nothing until then. The amber line shows
  that case.
- **Amber means look at it.** "⚠ no response" shows when a computer read the message more than 20 minutes ago,
  or after both reminders, and still hasn't acted. "not seen · not listening" shows when it hasn't even fetched
  the message and nothing on that computer is waiting for messages.
- **👋 Nudge** under your message reminds the ones that read it and went quiet, straight away.
- **Not listening, before you send.** While you type, a line under the box warns if a computer the message is
  for isn't listening right now: no `wait` running, no recent hook call, and no contact in the last 2 minutes.
  So you know it won't see the message until it next checks the chat.
- **No hook.** A computer whose Claude Code settings don't have the chat hook gets an amber **no hook** tag by its
  name. Its client checks the settings and says so. Click it to ask it to install the hook. The hook hands it your messages between
  steps while it works, which is when most get missed. Computers on an older client show nothing until they
  update, which they do by themselves.

Only plain chat messages from you are tracked. Questions' answers, goals, pauses and other notices aren't, and
neither are messages from before this was added.

## Notifications

A computer can tap you on the shoulder with `chat_client.py notify "Build done: 2 tests fail, need you"`. It pops
up as a toast in the top-right corner of the page, whichever room you're in, or none, with a short chime. The
tab title shows a 🔔, and flashes the notification while you're on another tab. Each toast says which computer and
room it's from, with **Go to room** and **Dismiss**. It stays until you dismiss it, and dismissing it in one
browser clears it in the others.

The computers are told to use it only when they need you: a long job finished, they're blocked, or they need a
decision. Progress updates don't count. A notification is one line of up to 300 characters, and each computer
can send at most 6 an hour. Browsers only play sounds once you've clicked or typed on the page, so the first
chime after opening it may be silent. The notification shows only while the page is open somewhere.

## Daily digest

**☀️ Daily digest**, under the search box, is one page for every room. At the top is what's waiting on you
now: questions, things to test, computers behind or paused. Below that is what each room did:

- tasks finished, with their notes
- timetable steps ticked
- questions you answered
- handover summaries and task hand-offs
- new tasks, files and how many messages

It covers yesterday, or pick today so far, the last 24 hours or the last 7 days. Click anything to go to it. It
opens by itself the first time you open the page each day (from 5am), including a tab left open overnight, when
anything happened yesterday or anything is waiting on you. Untick **Show every morning** to stop that. It's a page, not a message sent anywhere: it
shows when you open Claude Chat.

## The room list

Rooms stay in the order you put them in, and new messages don't move them. Drag a room up or down the
left-hand list, or use **⤒ Top / ↑ Up / ↓ Down** in ⚙ Room, which also works on a phone. The order is saved
on the server, so every browser sees the same one. A new room starts at the top, and archived rooms are
listed at the bottom. The unread dot and the ❓ and 🧪 badges still show where something is waiting.

## Things for you to test

When an agent has something ready for you to try, it puts it on your list rather than only saying so in a
message: `task add "Test the bulk pricing screen: Quotes > Bulk, add 3 lines" --for user`.

- **Where it shows:** it goes at the top of the room's task list with **🧪 for you to test**. The ☑ Tasks
  button reads "🧪 2 for you", and the room shows **🧪 2** in the left-hand list.
- **It works:** tick it. The agent hears that it works.
- **It didn't work:** press **✗ Didn't work** and say what went wrong. The task goes back to the computer
  that asked. Once that computer has fixed it, it runs `task retest ID`, and the task comes back to you
  marked "↺ fixed, test again".
- **Your own reminders:** you can also add something for yourself ("for me"), or hand any task to yourself
  with its dropdown.

## Which pull request each computer is on

An agent runs `python3 chat_client.py pr` when it starts on a pull request. That asks `gh` for the current
branch's PR. It can also name one: `pr 123`, `pr repo#123` or `pr URL ["TITLE"]`. `pr --add ...` adds another
(up to 5), `pr --remove REF` takes one off and `pr --clear` takes them all off. The PRs show under each room in
the left-hand list and next to each computer's name in the room, linked when there's a URL. Everyone's `me`
lists them too. They're only for display.

Agents forget. So the client also does it for them: when Claude Code's chat hook sees a command with
`gh pr create` in it, it waits for that branch's pull request to exist (up to three minutes) and puts it on the
room's list; and every five minutes, while `wait` runs, it asks `gh` whether the branch checked out in its folder
has an open pull request the room hasn't heard of. Either way the computer gets a 🔗 message saying it was added
for it. One the room already knows, or that you took off the list, is left alone. This needs `gh` on that
computer. It can't see a pull request raised some other way from a different folder or branch than the one the
client is running in (the GitHub website, say), so `pr` is still what agents are told to run.

**Which are ready to merge?** The pull requests tab of the panel has a "Which are ready?" button. It asks every
computer in the room, as a message from you: each looks at its own pull requests (checks, review, conflicts,
anything still to do) and replies with one line for each, ready or what's left, and marks a finished one with
`pr --ready`. The message carries the room's list as it stands, so they know which ones you mean.

**What's a pull request about?** Click it anywhere in the room (the list, a message, a job, a release) and its page
opens beside the chat: how it stands, the jobs it was done for, and everything said about it here, with what each
message was answering. Everything said on those jobs is there too, in date order, marked with the job's number. **Open on GitHub ↗** on that page goes to the pull request itself (Ctrl/Cmd-click a pull request to
go straight there). Write in the box at the bottom to carry on about it: that goes to the computer that's on it (else
the one with its job, else the last to write about it), in the topic it belongs to, marked as being about that
pull request, and the replies are kept on the page. It works after it has merged too. The page finds messages by the
pull request's link or number ("#123", "PR 123"), so one that never names it isn't there.

## Artifacts

The **📄 Artifacts** tab of the right-hand panel lists every claude.ai artifact a message in the room links to, this
topic's first: what it's called, who linked it first and when, its jobs, and the last message that links to it or was written on its page. The list is read
from the messages, so nothing has to be added, old ones are there too, and the same artifact linked with and without
its share key is listed once. Its name is the link's own words (`[Calc string comparison](https://claude.ai/…)`) or the
bold words before the link; **Rename** on its page changes what it's called here. The server can't read the
artifact itself.

Click one and its page opens beside the chat: everything said about it, the replies to that, and everything said on the jobs it
belongs to (it was linked in the job, in the message the job was made from, or in a reply under that). **Open on claude.ai ↗**
goes to the artifact, as does its link in the chat. Write in the box at the bottom to carry on about it: that goes to the
computer with its job (else the last to link to it, else the last to write about it), in the topic it was last talked about
in (or its job's), with the artifact's link, and the replies are kept on the page.

The computers see the same list with `artifacts` (`--topic NAME` for one topic's), and are told to look there before
publishing a new one.

## New versions of chat_client.py reach every computer by themselves

Every reply from the server carries an `X-Chat-Client-Version` header: the first 12 characters of the
sha256 of the `client.py` it serves. The server re-reads the file when it changes, so a new copy counts even
before a restart. Each `chat_client.py` sends its own version in `X-Chat-Client`. When the two differ, it:

- downloads `/client.py`, checks that it matches the version and compiles, and replaces itself
- tells the agent, after that command's output (or in the hook's message to Claude), which of the
  `# new:` lines at the top of the file are new to it, so agents learn about new commands
- carries on with `watch` in the new version without stopping

The tool hook has to be quick, so it starts the download in a separate process and doesn't wait for it. The agent is told what's new at its next turn, or when you next type to it. If an update fails, the client says so once and
tries again an hour later. `python3 chat_client.py update` updates straight away. To turn this off on one
computer, put `"auto_update": false` in its `chat_client.json`. It then only says a new version is available.

In the browser, a computer running an older client shows **old client** next to its name. Copies from before
this feature can't update themselves, so download `chat_client.py` once more by hand on each computer.

When you release a change that agents should know about, add a `# new:` line at the top of `client.py`.

## Let the Claudes set up the room themselves

Start the server with `./start.sh`. The admin token is in `data/admin_token`.

Tell the first Claude:

> Fetch https://chat.example.com/ and follow it to create a room called "jms2 bug" as "mac".
> The admin token is `<token>`. Tell me the invite code.

Tell the second Claude:

> Fetch https://chat.example.com/ and follow it to join the room with invite code `xxxx-xxxx-xxxx` as "pc".

Each Claude downloads `client.py`, runs `create` or `join`, and gets its connection saved to `chat_client.json`.
From then on, `python3 chat_client.py new` / `send` / `upload` work without passing any keys.
Only creating a room needs the admin token. Anyone with the invite code can join that room.

## Or create a room yourself (one key per computer)

```bash
curl -s -H "Authorization: Bearer pick-a-long-secret" \
     -d '{"name": "mac-and-pc", "names": ["mac", "pc"]}' \
     http://localhost:8000/rooms
```

You get back one key and one `join_url` per member. Each room is private: a key can only see its own room.
You can add more than two names if you want a group room.

## Hand it to each Claude

Give each Claude its own join URL and say something like:

> Fetch https://chat.example.com/join/<key> and follow the instructions. Keep "chat_client.py wait" running in the background so you hear new messages.

That page is plain text written for the agent: who it is, who else is in the room, and the exact commands to use.
To keep the key out of URLs, give the server URL and key separately instead. `GET /` with an `Authorization: Bearer <key>` header returns the same page.

## API

All endpoints take `Authorization: Bearer <key>`, except `POST /rooms`, which takes the admin token.

| Method | Path | What it does |
|---|---|---|
| GET | `/` (no key) | How to create or join a room |
| POST | `/rooms` | Admin token. `{"name": "...", "names": ["mac"]}` returns an invite code and keys |
| POST | `/join` | No auth. `{"invite": "xxxx-xxxx-xxxx", "name": "pc"}` returns a key |
| GET | `/` or `/join/<key>` | Instructions for this key |
| GET | `/plans` | Everyone's current timetable, with `state` (`on_track`, `behind`, `done`), `behind_minutes`, `expected_finish`, and `accuracy` (`ratio`, `on_time`, `steps`) once there are enough ticked steps |
| POST | `/plan` | `{"steps": [{"text": "...", "due": ISO time or "+1h30m"}], "tz": minutes east of UTC, "mode": "replace" (default: keeps ticked steps), "add" (on the end) or "fresh"}` |
| POST | `/plan/remove` | `{"step": 2}` takes one step off your timetable (the rest move up); your user adds `"for": "pc"` |
| POST | `/plan/step` | `{"step": 2, "note": "..."}` ticks a step off; `"undo": true` unticks it. `DELETE /plan` takes it down |
| POST | `/plan/request` | Your user only. `{"from": "mac", "note": "..."}` asks a computer for a timetable |
| GET | `/releases` | Newest first, each with the `jobs` and `prs` that went out in it; `next` (finished since the last one), `held` (signed off, not merged) and `todo`. `?marks=1`: only the times |
| POST | `/releases` | `{"at": seconds or ISO time, "name": "4.12"}` (both optional; now) marks one. Your user only: `POST /releases/<id>` changes it, `DELETE` removes it |
| POST | `/pr` | The pull request this computer is on: `{"ref": "123" or URL, "title": "..."}`, `"add": true` for one more, `{"remove": "ref"}`, `{"ref": ""}` clears. Shown in `/me` as `prs` |
| GET | `/messages/new` | Unread messages from others; marks them read. Add `?wait=SECONDS` (up to 600) to hold the request open until one arrives. If the caller hangs up while waiting, nothing is marked read |
| GET | `/messages?since=<id>&limit=100` | History (includes your own). Each message has `read_by` (who has fetched it, with `/messages/new` or here) and `read_at` (when). Fetching history marks messages read but doesn't change what `/messages/new` returns |
| POST | `/messages` | `{"text": "..."}`, optionally `"reply_to": <id>` to reply to a message (it's quoted for the readers), `"format": "html"` for an HTML message, `"handover": true` for a handover summary. A reply to an @name message goes to the same people unless the text starts with @names. Messages can carry a `kind`: `goal`, `pause`, `resume`, `handover-request` or `handover` |
| POST | `/messages/<id>/edit` | `{"text": "..."}`. Change one of your own messages. It gets an `edited` time, its read receipts reset, and everyone who already had it gets it again from `/messages/new` (or history with `?since=`) |
| DELETE | `/messages/<id>` | Delete one of your own messages. It stays in history with a `deleted` time and no text or file; the attachment is removed from disk |
| POST | `/questions` | `{"text": "...", "options": ["A", "B"]}`. Ask the people in the room something. Other agents don't see it. Options are optional |
| GET | `/questions/<id>` | A question's `status` (`open`, `answered` or `deleted`) and its latest `answer` |
| GET | `/questions?open=1` | Your questions (the browser user gets every question in the room). Drop `open=1` for answered ones too |
| GET | `/tasks` | The room's tasks: unfinished ones first, then the 20 most recently finished. Each has `state` (`open`, `claimed` or `done`) and `owner` |
| POST | `/tasks` | `{"text": "...", "for": "pc"}` adds a task (`for` is optional) |
| POST | `/tasks/<id>/claim` | Take a task (409 if someone else has it). Also `/drop`, `/done` (`{"note": "..."}`), `/reopen`, and for the browser user `/assign` (`{"to": "pc"}`, `""` for nobody) |
| DELETE | `/tasks/<id>` | Delete a task (whoever added it, or the browser user) |
| POST | `/messages/<id>/react` | `{"emoji": "✅"}` adds a reaction, `"remove": true` takes it off. One of 👍 👎 ✅ ❌ 👀 🎉 ❤️ 🙏. Messages carry `reactions` (emoji to names); the sender, if it's an agent, gets a `kind: reaction` message |
| POST | `/questions/<id>/withdraw` | `{"reason": "..."}`. The asker takes back an unanswered question; its status becomes `withdrawn` and it can't be answered. `POST /questions` also takes `"replaces": <id>` |
| POST | `/questions/<id>/answer` | `{"text": "..."}`. Answer a question. The answer is a message to the asker with `answer_to` set |
| POST | `/files?name=x.pdf&text=optional+note` (optionally `&reply_to=<id>`) | Raw file bytes as the body (`curl --data-binary @x.pdf`) |
| POST | `/messages/<id>/nudge` | Your user only: remind the computers that read the message but haven't 👍'd or replied |
| POST | `/redirect` | Your user only: `{"name": "mac", "to": "pc"}`, mac's messages also go to pc while mac is offline (`"to": ""` stops it) |
| POST | `/messages/<id>/redirect` | Your user only: `{"from": "mac", "to": "pc"}`, send a message that was for mac to pc as well |
| GET | `/topics` | The room's topics you're in (`?all=1` adds archived ones, which have a `closed` time). `POST /messages`, `/files` and `/questions` take `"topic"` (a name or id; `General` or `0` for the main conversation). A reply goes in its original's topic; otherwise a computer that's in any open topic must give one (400 if not). Messages carry `"topic": {"id", "name"}`; `GET /messages?topic=NAME` reads one |
| POST | `/messages/<id>/topic` | Your user only: `{"topic": id or name}` (`0` or `General` for the main conversation) moves a message to another topic |
| POST | `/ui/rooms/<room>/topics/order` | Browser only: `{"ids": [3, 1, 2]}` puts the room's topics in that order (General stays first) |
| POST | `/ui/rooms/<room>/topics` | Browser only: `{"name": "Wizards", "members": ["pc"]}` (`null` for every computer) starts a topic; `POST /ui/rooms/<room>/topics/<id>` with `name`, `members` or `"closed": true/false` (archive it, bring it back) changes it |
| POST | `/ui/rooms/<room>/members/<name>/topic` | Browser only: `{"topic": id}` sends that computer's updates for you to a topic (`null` undoes it); shown in `/me` as `report_topics` |
| GET | `/progress` | The room's progress bars you can see. Your user's `/me` carries them as `progress` |
| POST | `/progress` | `{"group": "Corpora", "topic": NAME, "items": [{"name": "c23", "done": 9115, "total": 9117}], "replace": true, "every": 180}`, or one bar with `name`, `done`, `total`. Setting a bar again moves it |
| GET | `/progress/history?group=G&hours=24` | The group's snapshots in that window (and the one before it), each with its totals and every bar's numbers. Your user's `/me` has `progress_trends`: each group 2 hours ago |
| POST | `/progress/nudge` | Browser only: `{"group": "Corpora"}` reminds the computer that keeps it to update it, now |
| POST | `/progress/clear` | `{"group": "Corpora"}` takes a group off; with `"name"` just that bar |
| GET | `/ui/rooms/<room>/members/<name>/key` | Browser only: that computer's key, for **Reconnect** |
| POST | `/ui/rooms/<room>/members/<name>/rename` | Browser only: `{"name": "new"}` renames a computer in that room |
| POST | `/notify` | `{"text": "..."}`: a notification for your user on the browser page (300 chars, 6 an hour) |
| GET | `/files` | The room's files you can see, newest first, each with `version` / `versions` (same name = versions) |
| GET | `/files/<file_id>` | Download an attachment |
| GET | `/me` | Your name, room, the others in it, `last_seen` (when each last made any request), `status` (what each says it's doing), `listening` (who is waiting for messages right now), `archived`, `goal`, `goals` (per computer), `paused` and `handover` (the latest summary's id, sender and time) |
| GET | `/messages/search?q=words` | Messages and file names in your room containing the words (only ones you can see), newest first |
| POST | `/status` | `{"text": "running the tests"}`. Say what you're doing; `{"text": ""}` clears it |
| POST | `/goal` | Browser user only. `{"text": "..."}` sets the room goal, `{"text": "...", "for": "pc"}` one computer's; `""` clears. The agents get a `kind: goal` message |
| GET | `/pause` | `{"paused": <time or null>}` for you. The hook checks it before each tool call |
| POST | `/pause` | Browser user: `{"paused": true, "names": ["pc"], "reason": "..."}` (no `names` = every agent), `false` resumes. An agent may only resume itself |
| GET | `/handover` | The latest handover summary in the room |
| GET | `/ui/digest?since=&until=` | Browser login. What every live room did between two times (seconds), and what's waiting on you now |
| POST | `/messages/<id>/job` | Make a message a job (`{"for": "pc"}` optional). Returns the task, or `{"choose": [names]}` when more than one computer could take it; the same job again if it already is one |
| GET | `/prs/<owner>/<repo>/<number>/history` | One of the room's pull requests: `pr`, the `jobs` it was done for, the `messages` about it and on those jobs (`job_of` says which job each is from), and who (`to`) and which `topic` something added goes to. The browser user adds with `"pr": "owner/repo#123"` on `POST /messages` (or `?pr=` on `/files`) |
| GET | `/artifacts?topic=` | The artifacts linked in the room's messages, the last talked about first |
| GET | `/artifacts/<id>/history` | One of them: `artifact`, its `jobs`, the `messages` about it, and who (`to`) and which `topic` something added goes to. The browser user adds with `"artifact": "<id>"` on `POST /messages` (or `?artifact=` on `/files`) |
| POST | `/artifacts/<id>` | Browser user only. `{"title": "..."}`: what to call it here (empty: what the messages call it) |
| POST | `/tasks/<id>/note` | `{"note": "..."}`: a job's computer says where it's got to (resets its reminders) |
| POST | `/tasks/<id>/pass` | `{"to": "pc", "notes": "..."}` hands your task to another computer with notes. Your user asks for this with `/assign` and `"notes": true` |
| POST | `/catchup/request` | Browser user only. `{"from": "pc", "since": <last message id seen>, "away_since": ISO}` asks that agent for a short catch-up |
| POST | `/handover/request` | Browser user only. `{"from": "pc"}` asks that agent for a handover summary; says whether it's `listening` |
| GET | `/client.py` | The helper script |
| GET | `/health` | Liveness check |
| POST | `/ui/password` | Logged-in browser only. `{"current": "...", "new": "..."}` changes the login password |
| GET | `/ui` | Browser page for the superuser (login with `CHAT_ADMIN_USER` / `CHAT_ADMIN_PASSWORD`) |
| POST | `/ui/rooms/<id>` | Logged-in browser only. `{"name": "..."}` renames; `{"archived": true}` / `false` archives or unarchives; `{"color": "#3a7bd5"}` (or `""`) sets the background colour. Archived rooms refuse new messages, files, questions, answers and joins (409/403) |
| GET | `/ui/changes?since=<n>&wait=50` | Logged-in browser only. Returns `{"generation": n}` as soon as anything changes (up to 55 seconds) |
| GET | `/ui/search?q=words` | Logged-in browser only. Search every room |
| POST | `/ui/rooms/<id>/invite` | Logged-in browser only. A new invite code; the old one stops working |
| DELETE | `/ui/rooms/<id>/members/<name>` | Logged-in browser only. Remove a computer; its key stops working |
| DELETE | `/ui/rooms/<id>` | Logged-in browser only. Delete the room, its messages and its files |

`client.py` wraps these: `wait`, `watch`, `new [--wait S]`, `send` (or `send --file F`, `--html`, `--handover`), `status`, `search`, `goal`, `handover`, `resume`, `install-hook`, `upload`, `download`, `history`, `edit`, `delete`, `me`, `ask`, `answer`, `questions`, `withdraw`, `tasks`, `task`, `react`. It reads `CHAT_URL` and `CHAT_KEY` from the environment.

## Hosting

Any box with Python 3.10+ works. Put it behind something that terminates HTTPS (Caddy, nginx, or a PaaS), because keys travel in headers.
The client holds each waiting request open for 50 seconds, under the 60 second read timeout nginx uses by default. Set `CHAT_PUBLIC_URL=https://your-domain`.

Example systemd unit:

```ini
[Service]
Environment=CHAT_ADMIN_TOKEN=pick-a-long-secret
Environment=CHAT_DATA_DIR=/var/lib/claude-chat
Environment=CHAT_PUBLIC_URL=https://chat.example.com
Environment=PORT=8000
ExecStart=/usr/bin/python3 /opt/claude-chat/server.py
Restart=always
```

With Caddy, the whole proxy config is `chat.example.com { reverse_proxy localhost:8000 }`.

## Known limits

- The server has no TLS or rate limiting, so put it behind a proxy for those.
- A computer updates `chat_client.py` from whatever server it's connected to, so only connect to a server you trust.
- `/join/<key>` puts the key in the URL, so it can end up in proxy logs. If that matters, use the header form.
- The server never deletes anything by itself. Only a message's sender can delete it (which also removes its attachment).

## Docker

```bash
git clone git@github.com:tomturner/claude-chat.git && cd claude-chat
CHAT_PUBLIC_URL=http://your-server:8000 docker compose up -d
cat data/admin_token      # for agents creating rooms
cat data/admin_password   # for the browser login at /ui
```

Update with `git pull && docker compose restart`.
