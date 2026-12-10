import asyncio

import humanize
from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.errors import FloodWait, InputUserDeactivated, UserIsBlocked
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from bot import Bot
from config import (
    ADMINS, CUSTOM_CAPTION, DELIVERY_STICKER, DISABLE_CHANNEL_BUTTON,
    FILE_AUTO_DELETE, FORCE_MSG, LOGGER, MAX_BATCH_SIZE, PROTECT_CONTENT,
    START_IMAGE, START_MSG, UPDATES_CHANNEL,
)
from database.database import add_user, count_users, del_user, get_user_ids, present_user
from helper_func import decode, esc, get_messages, subscribed
from tasks import track_background

logger = LOGGER(__name__)

file_auto_delete = humanize.naturaldelta(FILE_AUTO_DELETE)
BROADCAST_PAGE = 100

START_BUTTONS = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("💖 Updates", url=f"https://t.me/{UPDATES_CHANNEL}"),
            InlineKeyboardButton("😎 About", callback_data="about"),
        ],
        [
            InlineKeyboardButton("🆘 Help", callback_data="help"),
            InlineKeyboardButton("📜 Commands", callback_data="commands"),
        ],
    ]
)


def _range_ids(start: int, end: int):
    if start <= end:
        return range(start, end + 1)
    return range(start, end - 1, -1)


def _resolve_ids(client: Client, string: str):
    """Turn a decoded link payload into storage-channel message IDs."""
    argument = string.split("-")
    channel_id = abs(client.db_channel.id)
    if not channel_id:
        return None

    try:
        if string.startswith("rget-") and len(argument) == 3:
            ids = _range_ids(
                int(argument[1]) // channel_id,
                int(argument[2]) // channel_id,
            )
        elif len(argument) == 3:
            ids = _range_ids(
                int(argument[1]) // channel_id,
                int(argument[2]) // channel_id,
            )
        elif len(argument) == 2:
            ids = [int(argument[1]) // channel_id]
        else:
            return None
    except (ValueError, TypeError, OverflowError):
        return None

    if len(ids) > MAX_BATCH_SIZE:
        return None
    return ids


async def delete_files(messages, client: Client, status: Message) -> None:
    await asyncio.sleep(FILE_AUTO_DELETE)
    for msg in messages:
        try:
            await client.delete_messages(chat_id=msg.chat.id, message_ids=[msg.id])
        except Exception as exc:
            logger.warning("Could not delete delivered message %s: %s", msg.id, exc)
    try:
        await status.edit_text(
            "✓ <b>Files Deleted</b>\n\nYour files were removed automatically. 🔐"
        )
    except Exception as exc:
        logger.debug("Could not update auto-delete status: %s", exc)


async def _deliver_files(client: Client, message: Message, ids, protect: bool) -> None:
    """Shared delivery path for single, batch and restricted-batch links."""
    status = await message.reply(
        "⏳ <b>Processing Request…</b>\n\nFetching your file, please wait."
    )
    try:
        try:
            messages = await get_messages(client, ids)
        except Exception as exc:
            logger.error("Could not fetch messages for link: %s", exc)
            await message.reply_text(
                "✗ <b>Something Went Wrong</b>\n\nWe couldn't retrieve your file right now.\n\n"
                "<blockquote>Please try the link again in a moment.</blockquote>"
            )
            return

        sent_msgs = []
        for msg in messages:
            if CUSTOM_CAPTION and msg.document:
                caption = CUSTOM_CAPTION.format(
                    previouscaption="" if not msg.caption else msg.caption.html,
                    filename=esc(msg.document.file_name or "File"),
                )
            else:
                caption = "" if not msg.caption else msg.caption.html

            # Kept for backwards compatibility with the existing setting:
            # True preserves buttons already attached to the stored message.
            reply_markup = msg.reply_markup if DISABLE_CHANNEL_BUTTON else None

            for attempt in range(2):
                try:
                    sent = await msg.copy(
                        chat_id=message.from_user.id,
                        caption=caption,
                        parse_mode=ParseMode.HTML,
                        reply_markup=reply_markup,
                        protect_content=protect,
                    )
                    sent_msgs.append(sent)
                    break
                except FloodWait as exc:
                    if attempt == 1:
                        logger.warning("FloodWait while delivering %s: %s", msg.id, exc.value)
                        break
                    await asyncio.sleep(exc.value)
                except Exception as exc:
                    logger.warning("Could not copy message %s: %s", msg.id, exc)
                    break

        if not sent_msgs:
            await message.reply_text(
                "✗ <b>File Unavailable</b>\n\n"
                "<blockquote>This link has been revoked or the file no longer exists.</blockquote>"
            )
            return

        if DELIVERY_STICKER:
            try:
                await client.send_sticker(
                    chat_id=message.from_user.id, sticker=DELIVERY_STICKER
                )
            except Exception as exc:
                logger.debug("Could not send delivery sticker: %s", exc)

        expiry = await client.send_message(
            chat_id=message.from_user.id,
            text=(
                "⏳ <b>Temporary Delivery</b>\n\n"
                f"⏰ <b>Expires in:</b> <code>{esc(file_auto_delete)}</code>\n\n"
                "<blockquote>⚠️ Save this file to <b>Saved Messages</b> or download it quickly "
                "before it disappears!</blockquote>"
            ),
        )
        track_background(asyncio.create_task(delete_files(sent_msgs, client, expiry)))
    finally:
        try:
            await status.delete()
        except Exception:
            pass


@Bot.on_message(filters.command("start") & filters.private & subscribed)
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id
    try:
        if not await present_user(user_id):
            await add_user(user_id)
    except Exception as exc:
        logger.warning("Could not register user %s: %s", user_id, exc)

    if len(message.text) > 7:
        payload = message.text.split(" ", 1)[1].strip()
        try:
            string = await decode(payload)
        except Exception as exc:
            logger.info("Invalid link payload from %s: %s", user_id, exc)
            await message.reply_text(
                "✗ <b>Invalid Link</b>\n\n<blockquote>This share link is malformed.</blockquote>"
            )
            return

        ids = _resolve_ids(client, string)
        if not ids:
            await message.reply_text(
                "✗ <b>Invalid Link</b>\n\n"
                f"<blockquote>The link is invalid or exceeds the {MAX_BATCH_SIZE}-post limit.</blockquote>"
            )
            return

        await _deliver_files(client, message, ids, protect=string.startswith("rget-"))
        return

    caption = START_MSG.format(
        first=message.from_user.first_name,
        last=message.from_user.last_name,
        username=None if not message.from_user.username else "@" + message.from_user.username,
        mention=message.from_user.mention,
        id=user_id,
    )
    try:
        await message.reply_photo(
            photo=START_IMAGE, caption=caption, reply_markup=START_BUTTONS, quote=False
        )
    except Exception as exc:
        logger.warning("Start image unavailable, using text: %s", exc)
        await message.reply_text(caption, reply_markup=START_BUTTONS, quote=False,
                                 disable_web_page_preview=True)


@Bot.on_message(filters.command("start") & filters.private)
async def not_joined(client: Client, message: Message):
    buttons = [[InlineKeyboardButton(text="📢 Join Channel", url=client.invitelink)]]
    try:
        buttons.append([
            InlineKeyboardButton(
                text="🔄 Try Again",
                url=f"https://t.me/{client.username}?start={message.command[1]}",
            )
        ])
    except IndexError:
        pass

    await message.reply(
        text=FORCE_MSG.format(
            first=message.from_user.first_name,
            last=message.from_user.last_name,
            username=None if not message.from_user.username else "@" + message.from_user.username,
            mention=message.from_user.mention,
            id=message.from_user.id,
        ),
        reply_markup=InlineKeyboardMarkup(buttons),
        quote=False,
        disable_web_page_preview=True,
    )


@Bot.on_message(filters.command("users"))
async def get_users(client: Bot, message: Message):
    status = await message.reply_text(
        "⏳ <b>Preparing Database Statistics…</b>", quote=False
    )
    total = await count_users()
    await status.edit(
        "📊 <b>Nex Share — Database Stats</b>\n\n"
        f"👥 <b>Total Users:</b> <code>{total}</code>\n"
        "🟢 <b>Bot Status:</b> <code>Active</code>\n"
        "🧠 <b>Database:</b> <code>MongoDB</code>"
    )


@Bot.on_message(filters.private & filters.command("broadcast") & filters.user(ADMINS))
async def send_text(client: Bot, message: Message):
    if not message.reply_to_message:
        notice = await message.reply(
            "⚠ <b>Action Required</b>\n\n"
            "Reply to any message with <code>/broadcast</code> to send it to all users. 🔊",
            quote=False,
        )
        await asyncio.sleep(8)
        await notice.delete()
        return

    broadcast_msg = message.reply_to_message
    status = await message.reply(
        "⏳ <b>Broadcasting Message…</b>\n\nSending to all users, please wait.", quote=False
    )
    total = successful = blocked = deleted = unsuccessful = 0
    skip = 0

    # Page through users instead of materialising the whole collection, and
    # retry FloodWait up to three times per recipient.
    while True:
        user_ids = await get_user_ids(skip, BROADCAST_PAGE)
        if not user_ids:
            break
        skip += len(user_ids)

        for chat_id in user_ids:
            total += 1
            for attempt in range(3):
                try:
                    await broadcast_msg.copy(chat_id)
                    successful += 1
                    break
                except FloodWait as exc:
                    if attempt == 2:
                        unsuccessful += 1
                        break
                    await asyncio.sleep(exc.value + 1)
                except UserIsBlocked:
                    await del_user(chat_id)
                    blocked += 1
                    break
                except InputUserDeactivated:
                    await del_user(chat_id)
                    deleted += 1
                    break
                except Exception as exc:
                    logger.warning("Broadcast to %s failed: %s", chat_id, exc)
                    unsuccessful += 1
                    break

        if total % (BROADCAST_PAGE * 5) == 0:
            await status.edit_text(
                f"⏳ <b>Broadcasting…</b>\n\n"
                f"👥 <b>Processed:</b> <code>{total}</code>\n"
                f"✓ <b>Sent:</b> <code>{successful}</code>"
            )
            await asyncio.sleep(0.5)

    await status.edit_text(
        "🎯 <b>Broadcast Completed</b>\n\n"
        f"👥 <b>Total Target:</b> <code>{total}</code>\n"
        f"✓ <b>Successful:</b> <code>{successful}</code>\n"
        f"🚫 <b>Blocked:</b> <code>{blocked}</code>\n"
        f"🚮 <b>Deleted Accounts:</b> <code>{deleted}</code>\n"
        f"⚠️ <b>Failed/Other:</b> <code>{unsuccessful}</code>"
    )
