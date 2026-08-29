from pyrogram import filters, Client
from pyrogram.types import Message, BotCommand
from bot import Bot
from config import OWNER_ID
from helper_func import esc

# Edit this list to control what shows up in Telegram's "/" command menu.
# Keep it to commands every user can actually run — admin-only commands
# (genlink, batch, rbatch, broadcast, restart, cancel, files) still work
# fine typed manually, they just don't need to clutter the public menu.
COMMANDS_TEXT = """
start - ⚡ Start the bot / open a shared link
users - 📊 View bot statistics
uptime - ⏱️ Check bot uptime & latency
id - 🆔 Get your Telegram user/chat ID
"""


@Bot.on_message(filters.command("setcmd") & filters.user(OWNER_ID))
async def set_commands(client: Client, message: Message):
    commands = []

    for line in COMMANDS_TEXT.strip().split("\n"):
        if "-" in line:
            cmd, desc = line.split("-", 1)
            commands.append(BotCommand(cmd.strip(), desc.strip()))

    if not commands:
        return await message.reply_text(
            "✗ <b>No Commands Found</b>\n\nThe configuration list is empty."
        )

    try:
        await client.set_bot_commands(commands)
        await message.reply_text(
            f"✓ <b>Command Menu Updated</b>\n\n{len(commands)} commands are now live."
        )
    except Exception as e:
        await message.reply_text(f"✗ <b>Error:</b> <code>{esc(e)}</code>")
