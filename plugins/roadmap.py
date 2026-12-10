from pathlib import Path

from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

from bot import Bot
from config import ADMINS, LOGGER, ROADMAP_CHANNEL
from database.database import get_setting, set_setting
from roadmap import render_roadmap

logger = LOGGER(__name__)

ROADMAP_FILE = Path(__file__).resolve().parent.parent / "ROADMAP.md"
SETTING_KEY = "roadmap_message_id"


def _load_rendered() -> str:
    text = ROADMAP_FILE.read_text(encoding="utf-8")
    return render_roadmap(text)


@Bot.on_message(filters.command("roadmap") & filters.private & filters.user(ADMINS))
async def roadmap_command(client: Client, message: Message):
    """Render ROADMAP.md and publish (or update) it in the roadmap channel.

    `/roadmap here` previews the rendered message in the current chat instead.
    """
    try:
        rendered = _load_rendered()
    except OSError as exc:
        logger.error("Cannot read ROADMAP.md: %s", exc)
        await message.reply_text("✗ <b>ROADMAP.md is missing from the deployment.</b>")
        return

    if len(message.command) > 1 and message.command[1].lower() == "here":
        await message.reply_text(
            rendered, quote=True, disable_web_page_preview=True,
            parse_mode=ParseMode.HTML,
        )
        return

    status = await message.reply_text("⏳ Publishing roadmap…", quote=True)
    saved_id = await get_setting(SETTING_KEY)

    if saved_id:
        try:
            await client.edit_message_text(
                chat_id=ROADMAP_CHANNEL,
                message_id=int(saved_id),
                text=rendered,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            await status.edit_text("✓ <b>Roadmap updated</b> in place.")
            return
        except Exception as exc:
            logger.warning("Could not edit roadmap post, publishing a new one: %s", exc)
            await set_setting(SETTING_KEY, None)

    try:
        posted = await client.send_message(
            chat_id=ROADMAP_CHANNEL,
            text=rendered,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
        await set_setting(SETTING_KEY, posted.id)
        try:
            await client.pin_chat_message(
                chat_id=ROADMAP_CHANNEL, message_id=posted.id
            )
        except Exception as exc:
            logger.info("Could not pin roadmap post: %s", exc)
        await status.edit_text(
            f"✓ <b>Roadmap published</b> to <code>{ROADMAP_CHANNEL}</code>."
        )
    except Exception as exc:
        logger.error("Could not publish roadmap: %s", exc)
        await status.edit_text(
            "✗ <b>Publish failed</b>\n\n"
            "Make sure the bot is admin in <code>ROADMAP_CHANNEL</code>."
        )
