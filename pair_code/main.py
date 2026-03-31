from __future__ import annotations

import asyncio
import logging
import signal
import sys

from aiogram import Bot, Dispatcher

from pair_code import config
from pair_code.bot.handlers import register
from pair_code.pair.handlers import register_pair
from pair_code.pair.manager import PairManager
from pair_code.sessions.manager import SessionManager
from pair_code.storage.db import init_db
from pair_code.worktrees.manager import WorktreeManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def idle_checker(mgr: SessionManager, bot: Bot, chat_id: int | None) -> None:
    while True:
        await asyncio.sleep(60)
        try:
            parked = await mgr.check_idle()
            if parked and bot and chat_id:
                from pair_code.activity.feed import broadcast

                for s in parked:
                    await broadcast(bot, chat_id, "idle", s, "auto-parked (idle)")
        except Exception as e:
            logger.error("Idle checker error: %s", e)


async def main() -> None:
    if not config.TELEGRAM_TOKEN:
        logger.error(
            "TELEGRAM_BOT_TOKEN not set.\n"
            "  1. Message @BotFather on Telegram → /newbot\n"
            "  2. Copy the token\n"
            "  3. Add to .env: TELEGRAM_BOT_TOKEN=your_token"
        )
        sys.exit(1)

    if not config.REPO_ROOT.is_dir() or not (config.REPO_ROOT / ".git").exists():
        logger.error(
            "REPO_PATH=%s is not a git repo.\n"
            "  Set REPO_PATH in .env to point to your project.",
            config.REPO_ROOT,
        )
        sys.exit(1)

    config.WORKTREE_BASE.mkdir(parents=True, exist_ok=True)

    db = await init_db(config.DB_PATH)
    wt_mgr = WorktreeManager(
        repo_root=config.REPO_ROOT,
        worktree_base=config.WORKTREE_BASE,
        base_branch=config.DEFAULT_BASE_BRANCH,
    )

    bot = Bot(token=config.TELEGRAM_TOKEN)
    dp = Dispatcher()

    session_mgr = SessionManager(db=db, worktree_mgr=wt_mgr)
    await session_mgr.restore_from_db()

    pair_mgr = PairManager(db=db, worktree_mgr=wt_mgr)

    # Pair mode handlers first — if no pair session, messages fall through to split mode
    register_pair(dp, pair_mgr, bot)
    register(dp, session_mgr, bot)

    idle_task = asyncio.create_task(idle_checker(session_mgr, bot, chat_id=None))

    async def shutdown(*_: object) -> None:
        logger.info("Shutting down — parking all active sessions...")
        for s in session_mgr.get_all_sessions():
            if s.status.value == "active":
                try:
                    await session_mgr.park(s.user_id)
                except Exception:
                    pass
        idle_task.cancel()
        await db.close()
        logger.info("Shutdown complete.")

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(shutdown()))

    logger.info("pair-code starting — polling Telegram...")
    logger.info("Repo: %s | Worktrees: %s", config.REPO_ROOT, config.WORKTREE_BASE)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
