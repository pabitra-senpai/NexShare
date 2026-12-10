import asyncio
import os
import sys

from pyrogram import filters

from bot import Bot
from config import OWNER_ID, LOGGER
from tasks import cancel_all

logger = LOGGER(__name__)

TEMP_FOLDERS = ["downloads", "temp"]


async def perform_restart(client) -> None:
    # Let the command handler finish before stopping the client.
    await asyncio.sleep(1.5)
    try:
        await client.stop()
    except Exception as exc:
        logger.error("Error stopping client: %s", exc)
    os.execl(sys.executable, sys.executable, *sys.argv)


@Bot.on_message(filters.command("restart") & filters.private & filters.user(OWNER_ID))
async def restart_bot(client, message):
    status = await message.reply_text(
        "♻️ <b>Restart Initiated</b>\n\n◌ Starting process…", quote=True
    )

    steps = [
        "⏳ Cancelling all ongoing tasks…",
        "🗑 Clearing temporary folders…",
        "🔄 Stopping bot and triggering server restart…",
    ]

    await asyncio.sleep(0.5)
    await status.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[0]}")
    cancelled = cancel_all()
    logger.info("Cancelled %s active task(s) during restart", cancelled)
    await asyncio.sleep(1)

    await status.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[1]}")
    for folder in TEMP_FOLDERS:
        if os.path.isdir(folder):
            for name in os.listdir(folder):
                try:
                    os.remove(os.path.join(folder, name))
                except OSError as exc:
                    logger.warning("Could not remove %s: %s", name, exc)
    await asyncio.sleep(1)

    await status.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[2]}")
    await asyncio.sleep(1)
    try:
        await status.delete()
    except Exception:
        pass

    asyncio.create_task(perform_restart(client))
