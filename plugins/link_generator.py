import asyncio

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot import Bot
from config import ADMINS, LOGGER, MAX_BATCH_SIZE
from database.database import add_file
from helper_func import encode, get_file_details, get_message_id
from tasks import cancel_user, forget, register

logger = LOGGER(__name__)

ASK_FILTER = (filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")
ASK_PROMPT = "<blockquote>🚫 Send /cancel to abort this task.</blockquote>"


async def _ask_for_post(client: Client, message: Message, text: str):
    """Ask until a valid DB-channel post is supplied, or timeout/cancel."""
    while True:
        try:
            reply = await client.ask(
                text=f"{text}\n\n{ASK_PROMPT}",
                chat_id=message.from_user.id,
                filters=ASK_FILTER,
                timeout=60,
            )
        except asyncio.TimeoutError:
            logger.info("Link generation timed out for user %s", message.from_user.id)
            return None
        except Exception as exc:
            logger.warning("ask() failed for user %s: %s", message.from_user.id, exc)
            return None

        msg_id = await get_message_id(client, reply)
        if msg_id:
            return reply, msg_id
        await reply.reply(
            "✗ <b>Invalid Post</b>\n\n"
            "That forwarded post or link is not from my designated DB channel. Please try again.",
            quote=True,
        )


def _share_markup(link: str, label: str = "🖇️ Share URL") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(label, url=f"https://telegram.me/share/url?url={link}")]]
    )


def _range_size(start: int, end: int) -> int:
    return abs(end - start) + 1


async def batch(client: Client, message: Message):
    first = await _ask_for_post(
        client,
        message,
        "📤 <b>Batch Mode — Step 1 of 2</b>\n\n"
        "Forward the <b>first message</b> from DB Channel (with quotes) or send the channel post link.",
    )
    if not first:
        return
    first_message, f_msg_id = first

    second = await _ask_for_post(
        client,
        message,
        "📤 <b>Batch Mode — Step 2 of 2</b>\n\n"
        "Forward the <b>last message</b> from DB Channel (with quotes) or send the channel post link.",
    )
    if not second:
        return
    second_message, s_msg_id = second

    if _range_size(f_msg_id, s_msg_id) > MAX_BATCH_SIZE:
        await second_message.reply(
            f"✗ <b>Batch Too Large</b>\n\nThis range contains more than "
            f"<code>{MAX_BATCH_SIZE}</code> posts. Please use a smaller range.",
            quote=True,
        )
        return

    string = f"get-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    try:
        await add_file(
            message.from_user.id, f_msg_id,
            f"Batch ({f_msg_id}\u2013{s_msg_id})", 0, link,
            kind="batch", end_msg_id=s_msg_id,
        )
    except Exception as exc:
        logger.error("Failed to index batch record: %s", exc)

    await second_message.reply_text(
        "✓ <b>Batch Link Generated</b>\n\n"
        f"🔗 <b>Share Link:</b>\n<code>{link}</code>\n\n"
        "<blockquote>Anyone with this link can retrieve every post in the batch.</blockquote>",
        quote=True,
        reply_markup=_share_markup(link),
    )


async def rbatch(client: Client, message: Message):
    first = await _ask_for_post(
        client,
        message,
        "🔐 <b>Restricted Batch — Step 1 of 2</b>\n\n"
        "Forward the <b>first message</b> from DB Channel (with quotes) or send the channel post link.",
    )
    if not first:
        return
    _, f_msg_id = first

    second = await _ask_for_post(
        client,
        message,
        "🔐 <b>Restricted Batch — Step 2 of 2</b>\n\n"
        "Forward the <b>last message</b> from DB Channel (with quotes) or send the channel post link.",
    )
    if not second:
        return
    second_message, s_msg_id = second

    if _range_size(f_msg_id, s_msg_id) > MAX_BATCH_SIZE:
        await second_message.reply(
            f"✗ <b>Batch Too Large</b>\n\nThis range contains more than "
            f"<code>{MAX_BATCH_SIZE}</code> posts. Please use a smaller range.",
            quote=True,
        )
        return

    string = f"rget-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    try:
        await add_file(
            message.from_user.id, f_msg_id,
            f"Restricted Batch ({f_msg_id}\u2013{s_msg_id})", 0, link,
            kind="rbatch", end_msg_id=s_msg_id,
        )
    except Exception as exc:
        logger.error("Failed to index restricted batch record: %s", exc)

    await second_message.reply_text(
        "✓ <b>Restricted Batch Link Generated</b>\n\n"
        f"🔗 <b>Restricted Link:</b>\n<code>{link}</code>\n\n"
        "<blockquote>Files delivered from this link are protected from forwarding or saving.</blockquote>",
        quote=True,
        reply_markup=_share_markup(link, "🖇️ Share Restricted URL"),
    )


async def link_generator(client: Client, message: Message):
    answer = await _ask_for_post(
        client,
        message,
        "📤 <b>Single Link Generator</b>\n\n"
        "Forward any message from DB Channel (with quotes) or send the channel post link.",
    )
    if not answer:
        return
    channel_message, msg_id = answer

    base64_string = await encode(f"get-{msg_id * abs(client.db_channel.id)}")
    link = f"https://t.me/{client.username}?start={base64_string}"
    file_name, file_size, _ = get_file_details(channel_message)
    try:
        await add_file(message.from_user.id, msg_id, file_name, file_size, link, kind="single")
    except Exception as exc:
        logger.error("Failed to index file record: %s", exc)

    await channel_message.reply_text(
        "✓ <b>Link Generated</b>\n\n"
        f"🔗 <b>Share Link:</b>\n<code>{link}</code>\n\n"
        "<blockquote>Anyone with this link can retrieve the file.</blockquote>",
        quote=True,
        reply_markup=_share_markup(link),
    )


async def _run_tracked(client: Client, message: Message, handler) -> None:
    user_id = message.from_user.id
    task = asyncio.create_task(handler(client, message))
    register(user_id, task)
    try:
        await task
    except asyncio.CancelledError:
        pass
    except Exception as exc:
        logger.error("Link generator failed for user %s: %s", user_id, exc)
    finally:
        forget(user_id, task)


@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command("cancel"))
async def cancel_process(client: Client, message: Message):
    if cancel_user(message.from_user.id):
        await message.reply_text(
            "✓ <b>Session Cancelled</b>\n\nYour ongoing process has been aborted successfully.",
            quote=True,
        )
    else:
        await message.reply_text(
            "⚠ <b>No Active Session</b>\n\nThere is no active task to cancel.",
            quote=True,
        )


@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command("genlink"))
async def handle_genlink(client: Client, message: Message):
    await _run_tracked(client, message, link_generator)


@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command("batch"))
async def handle_batch(client: Client, message: Message):
    await _run_tracked(client, message, batch)


@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command("rbatch"))
async def handle_rbatch(client: Client, message: Message):
    await _run_tracked(client, message, rbatch)
