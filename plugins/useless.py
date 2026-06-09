import time, asyncio
from datetime import datetime
from pyrogram import filters
from pyrogram.types import Message
from bot import Bot
from config import BOT_UPTIME_TEXT, USER_REPLY_TEXT, ADMINS
from helper_func import get_readable_time

# ===========================
# 🔹 UPTIME COMMAND
# ===========================
@Bot.on_message(filters.command("uptime"))
async def show_uptime(bot: Bot, message: Message):
    start_time = time.time()
    temp_msg = await message.reply_text("⏳ <b>Checking system health...</b>", quote=True)

    await asyncio.sleep(1)

    end_time = time.time()
    ping_ms = (end_time - start_time) * 1000
    now = datetime.now()
    delta = now - bot.uptime
    uptime_str = get_readable_time(delta.seconds)

    text = f"""🏓 <b>System Stats</b>
┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄
⏱️ <b>Ping:</b>    <code>{ping_ms:.2f} ms</code>
⏳ <b>Uptime:</b>  <code>{uptime_str}</code>

🍕 <i>Powered By Vibes & Pizza !!</i>
<i>@MyselfNeon</i>"""
    await temp_msg.edit(text)

# ===========================
# 🔹 AUTO REPLY FOR USERS
# ===========================
@Bot.on_message(filters.private & filters.incoming & ~filters.user(ADMINS) & ~filters.command(["uptime", "start", "id"]))
async def auto_reply(_, message: Message):
    if USER_REPLY_TEXT:
        reply_text = (
            f"👤 <b>Hello, {message.from_user.first_name}!</b>\n"
            f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
            f"{USER_REPLY_TEXT}"
        )
        await message.reply_text(reply_text)
