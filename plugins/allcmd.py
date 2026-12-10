from pyrogram import filters

from bot import Bot
from commands import build_bot_commands, collect_commands
from config import LOGGER, OWNER_ID
from helper_func import esc

logger = LOGGER(__name__)


@Bot.on_message(filters.command("allcmd") & filters.private & filters.user(OWNER_ID))
async def all_commands(client, message):
    """Publish every command the bot actually handles, in one shot."""
    names = collect_commands(client)
    if not names:
        await message.reply_text("✗ <b>No commands found</b> in the handler registry.")
        return

    try:
        await client.set_bot_commands(build_bot_commands(names))
    except Exception as exc:
        logger.error("Could not set command menu: %s", exc)
        await message.reply_text(f"✗ <b>Error:</b> <code>{esc(exc)}</code>")
        return

    listing = "\n".join(f"<code>/{esc(name)}</code>" for name in names)
    await message.reply_text(
        f"✓ <b>All {len(names)} commands registered</b>\n\n{listing}"
    )
