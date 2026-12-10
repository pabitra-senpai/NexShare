import asyncio

from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot import Bot
from config import ADMINS, CHANNEL_ID, DISABLE_CHANNEL_BUTTON, LOGGER
from database.database import add_file
from helper_func import encode, esc, get_file_details
from plugins.files import build_file_card

logger = LOGGER(__name__)

# Whitelisting media is safer than blacklisting commands: new commands keep
# working without having to be added to a list here.
MEDIA_FILTER = (
    filters.document
    | filters.video
    | filters.audio
    | filters.voice
    | filters.video_note
    | filters.photo
    | filters.animation
    | filters.sticker
)


@Bot.on_message(filters.private & filters.user(ADMINS) & MEDIA_FILTER)
async def channel_post(client: Client, message: Message):
    status = await message.reply_text(
        "⏳ <b>Processing File…</b>\n\nIndexing your upload, please wait.", quote=True
    )
    try:
        post = await message.copy(chat_id=client.db_channel.id, disable_notification=True)
    except FloodWait as exc:
        await asyncio.sleep(exc.value)
        try:
            post = await message.copy(chat_id=client.db_channel.id, disable_notification=True)
        except Exception as error:
            logger.error("Could not index upload: %s", error)
            await status.edit_text(
                "✗ <b>Something Went Wrong</b>\n\nThe file couldn't be indexed.\n\n"
                "<blockquote>Please try uploading it again.</blockquote>"
            )
            return
    except Exception as exc:
        logger.error("Could not index upload: %s", exc)
        await status.edit_text(
            "✗ <b>Something Went Wrong</b>\n\nThe file couldn't be indexed.\n\n"
            "<blockquote>Please try uploading it again.</blockquote>"
        )
        return

    converted_id = post.id * abs(client.db_channel.id)
    base64_string = await encode(f"get-{converted_id}")
    link = f"https://t.me/{client.username}?start={base64_string}"

    file_name, file_size, _ = get_file_details(message)
    try:
        file_db_id = await add_file(
            message.from_user.id, post.id, file_name, file_size, link, kind="single"
        )
    except Exception as exc:
        logger.error("Failed to index file record: %s", exc)
        file_db_id = None

    if file_db_id is not None:
        record = {"kind": "single", "file_name": file_name, "file_size": file_size, "link": link}
        text, markup = build_file_card(record, file_db_id, heading="File Indexed")
    else:
        text = (
            "✓ <b>File Indexed</b>\n\n"
            f"📄 <b>File:</b> <code>{esc(file_name)}</code>\n"
            f"🔗 <b>Share Link:</b>\n<code>{link}</code>\n\n"
            "<blockquote>Anyone with this link can retrieve the file.</blockquote>"
        )
        markup = InlineKeyboardMarkup(
            [[InlineKeyboardButton("🖇️ Share URL", url=f"https://telegram.me/share/url?url={link}")]]
        )
    await status.edit(text, reply_markup=markup, disable_web_page_preview=True)

    if not DISABLE_CHANNEL_BUTTON:
        channel_markup = InlineKeyboardMarkup(
            [[InlineKeyboardButton("🖇️ Share URL", url=f"https://telegram.me/share/url?url={link}")]]
        )
        try:
            await post.edit_reply_markup(channel_markup)
        except Exception as exc:
            logger.debug("Could not edit channel markup: %s", exc)


@Bot.on_message(filters.channel & filters.incoming & filters.chat(CHANNEL_ID))
async def new_post(client: Client, message: Message):
    if DISABLE_CHANNEL_BUTTON:
        return
    base64_string = await encode(f"get-{message.id * abs(client.db_channel.id)}")
    link = f"https://t.me/{client.username}?start={base64_string}"
    markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🖇️ Share URL", url=f"https://telegram.me/share/url?url={link}")]]
    )
    try:
        await message.edit_reply_markup(markup)
    except Exception as exc:
        logger.debug("Could not add share button to channel post: %s", exc)
