import time, asyncio
from datetime import datetime
from pyrogram import filters
from pyrogram.types import Message
from bot import Bot
from config import BOT_UPTIME_TEXT, USER_REPLY_TEXT, ADMINS
from helper_func import get_readable_time, esc

# ===========================
# 🔹 UPTIME COMMAND
# ===========================
@Bot.on_message(filters.command("uptime"))
async def show_uptime(bot: Bot, message: Message):
    start_time = time.time()
    temp_msg = await message.reply_text("⏳ <b>Checking System Health…</b>", quote=True)

    await asyncio.sleep(1)

    end_time = time.time()
    ping_ms = (end_time - start_time) * 1000
    now = datetime.now()
    delta = now - bot.uptime
    uptime_str = get_readable_time(delta.seconds)

    text = (
        "📊 <b>System Status</b>\n\n"
        f"⏱️ <b>Latency:</b> <code>{ping_ms:.2f} ms</code>\n"
        f"⏳ <b>Uptime:</b> <code>{uptime_str}</code>\n\n"
        "<blockquote>🍕 Powered by @AnidubflixHouse</blockquote>"
    )
    await temp_msg.edit(text)

# ===========================
# 🔹 AUTO REPLY FOR USERS
# ===========================
@Bot.on_message(filters.private & filters.incoming & ~filters.user(ADMINS) & ~filters.command(["uptime", "start", "id"]))
async def auto_reply(_, message: Message):
    if USER_REPLY_TEXT:
        reply_text = (
            f"👤 <b>Hello, {esc(message.from_user.first_name)}!</b>\n\n"
            f"{USER_REPLY_TEXT}"
        )
        await message.reply_text(reply_text)
