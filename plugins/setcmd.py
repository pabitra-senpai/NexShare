from pyrogram import Client, filters
from pyrogram.types import BotCommand, Message

from bot import Bot
from config import LOGGER, OWNER_ID
from helper_func import esc

logger = LOGGER(__name__)

# Only public commands go into Telegram's "/" menu. Admin/owner commands
# still work when typed manually.
COMMANDS = [
    ("start", "⚡ Start the bot / open a shared link"),
    ("users", "📊 View bot statistics"),
    ("uptime", "⏱️ Check uptime and database ping"),
    ("id", "🆔 Get your Telegram user/chat ID"),
]


@Bot.on_message(filters.command("setcmd") & filters.private & filters.user(OWNER_ID))
async def set_commands(client: Client, message: Message):
    commands = [BotCommand(command, description) for command, description in COMMANDS]
    if not commands:
        return await message.reply_text("✗ <b>No Commands Found</b>")
    try:
        await client.set_bot_commands(commands)
        await message.reply_text(
            f"✓ <b>Command Menu Updated</b>\n\n{len(commands)} commands are now live."
        )
    except Exception as exc:
        logger.error("Could not set bot commands: %s", exc)
        await message.reply_text(f"✗ <b>Error:</b> <code>{esc(exc)}</code>")
