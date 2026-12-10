import asyncio
import time
from datetime import datetime, timezone

from pyrogram import filters
from pyrogram.types import Message

from bot import Bot
from config import ADMINS, BOT_UPTIME_TEXT, LOGGER, POWERED_BY, USER_REPLY_TEXT
from database.database import present_user
from helper_func import esc, get_readable_time

logger = LOGGER(__name__)


@Bot.on_message(filters.command("uptime"))
async def show_uptime(bot: Bot, message: Message):
    status = await message.reply_text("⏳ <b>Checking System Health…</b>", quote=True)

    started = time.perf_counter()
    try:
        await present_user(message.from_user.id)
    except Exception as exc:
        logger.warning("DB ping failed: %s", exc)
    db_ms = (time.perf_counter() - started) * 1000

    # uptime is timezone-aware; total_seconds keeps days that .seconds drops.
    elapsed = int((datetime.now(timezone.utc) - bot.uptime).total_seconds())
    await status.edit(
        "📊 <b>System Status</b>\n\n"
        + BOT_UPTIME_TEXT.format(uptime=get_readable_time(elapsed)) + "\n\n"
        + f"🗄️ <b>Database Ping:</b> <code>{db_ms:.2f} ms</code>\n\n"
        + f"<blockquote>🍕 Powered by {POWERED_BY}</blockquote>"
    )


@Bot.on_message(
    filters.private
    & filters.incoming
    & ~filters.user(ADMINS)
    & ~filters.regex(r"^/")
)
async def auto_reply(_, message: Message):
    if not USER_REPLY_TEXT:
        return
    reply_text = (
        f"👤 Hi {esc(message.from_user.first_name)},\n\n{USER_REPLY_TEXT}"
    )
    await message.reply_text(reply_text)
