# pair-code

Pair programming via Telegram + Claude Code. Two people, one shared AI coding session, one branch.

## What is this?

A Telegram bot that lets hackathon teams (or any dev pair) share a single Claude Code session. Both people send messages in the same group chat, Claude sees who said what, and everyone works on the same codebase in real time.

```
Telegram Group
  |
  Gaurav: "add a dark mode toggle"
  Deesy:  "use CSS variables for the colors"
  Claude: [writes code — both see it]
  Gaurav: "/checkpoint dark mode done"
  Deesy:  "/endpair"  → PR created
```

## Two Modes

**Pair Mode** — both users share one Claude session, one branch
```
/pair dark-mode     ← start session
/join               ← teammate joins
(both send messages to Claude)
/driver @gaurav     ← only Gaurav talks, Deesy observes
/handoff            ← swap driver
/checkpoint "msg"   ← commit progress
/endpair            ← push + PR + cleanup
```

**Split Mode** — each user gets their own Claude session + branch
```
/claim backend-api  ← Gaurav gets feat/backend-api
/claim frontend-ui  ← Deesy gets feat/frontend-ui
(work independently)
/merge              ← PR per person
```

## Quick Start

### 1. Create a Telegram bot

Message [@BotFather](https://t.me/BotFather) on Telegram:
- `/newbot` → name it whatever you want
- Copy the bot token

### 2. Install

```bash
git clone https://github.com/gauravsurtani/pair-code.git
cd pair-code
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
# Edit .env:
#   TELEGRAM_BOT_TOKEN=your_token_here
#   REPO_PATH=/path/to/your/project
```

### 4. Run

```bash
python -m pair_code.main
```

### 5. Use

Add the bot to your Telegram group, then:
```
/start              ← see all commands
/pair my-feature    ← start pair programming
```

## Requirements

- Python 3.11+
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI installed and authenticated
- Git repo to work in
- Telegram bot token

## How It Works

```
Telegram Group Chat
    |
    ├── /pair, /join, /driver, /handoff, /checkpoint, /endpair
    ├── Regular messages → attributed & sent to shared Claude session
    |
    v
pair-code (Python asyncio)
    |
    ├── Telegram Bot (aiogram)         — parse commands, route messages
    ├── Pair Manager                   — shared session lifecycle
    ├── Session Manager                — solo session lifecycle
    ├── Claude Process                 — claude CLI subprocess wrapper
    ├── Worktree Manager               — git worktree isolation per task
    └── SQLite                         — persist sessions across restarts
    |
    v
Claude Code CLI (--print --resume)
    |
    v
Git worktree (isolated branch per task)
```

Each task gets its own git worktree. Claude runs as a subprocess via `claude --print --output-format stream-json --resume <session_id>`. Multi-turn context is preserved across messages.

## Configuration

| Env var | Default | Description |
|-|-|-|
| `TELEGRAM_BOT_TOKEN` | (required) | From BotFather |
| `REPO_PATH` | (required) | Path to the git repo to work in |
| `WORKTREE_BASE` | `/tmp/pair-code` | Where worktrees are created |
| `DEFAULT_BASE_BRANCH` | `main` | Branch to fork from |
| `MAX_SESSIONS` | `5` | Max concurrent sessions |
| `SESSION_BUDGET_USD` | `5.0` | Max API spend per session |
| `IDLE_TIMEOUT_SECONDS` | `600` | Auto-park after 10 min idle |

## License

MIT
