import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

REPO_ROOT = Path(os.environ.get("REPO_PATH", os.getcwd()))
WORKTREE_BASE = Path(os.getenv("WORKTREE_BASE", "/tmp/pair-code"))
CLAUDE_BIN = os.getenv("CLAUDE_BIN", "claude")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
DB_PATH = Path(os.getenv("DB_PATH", str(WORKTREE_BASE / "state.db")))
DEFAULT_BASE_BRANCH = os.getenv("DEFAULT_BASE_BRANCH", "main")
MAX_SESSIONS = int(os.getenv("MAX_SESSIONS", "5"))
SESSION_BUDGET_USD = float(os.getenv("SESSION_BUDGET_USD", "5.0"))
IDLE_TIMEOUT_SECONDS = int(os.getenv("IDLE_TIMEOUT_SECONDS", "600"))
MAX_CRASH_RETRIES = int(os.getenv("MAX_CRASH_RETRIES", "3"))
