from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from config import ADMINS
from helper_func import encode, get_message_id, get_file_details
from database.database import add_file
import asyncio

ACTIVE_TASKS = {}

# ================== Batch Command ================== #
async def batch(client: Client, message: Message):
    while True:
        try:
            first_message = await client.ask(
                text="📤 <b>Batch Mode — Step 1</b>\n"
                     "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                     "Forward the <b>first message</b> from DB Channel (with quotes) or send the channel post link.\n\n"
                     "<i>🚫 Send /cancel to abort current task.</i>",
                chat_id=message.from_user.id,
                filters=((filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")),
                timeout=60
            )
        except:
            return
        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply(
                "❌ <b>Invalid Post</b>\n"
                "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                "This forwarded post or link is not from my designated DB Channel. Please try again.",
                quote=True
            )
            continue

    while True:
        try:
            second_message = await client.ask(
                text="📤 <b>Batch Mode — Step 2</b>\n"
                     "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                     "Forward the <b>last message</b> from DB Channel (with quotes) or send the channel post link.\n\n"
                     "<i>🚫 Send /cancel to abort current task.</i>",
                chat_id=message.from_user.id,
                filters=((filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")),
                timeout=60
            )
        except:
            return
        s_msg_id = await get_message_id(client, second_message)
        if s_msg_id:
            break
        else:
            await second_message.reply(
                "❌ <b>Invalid Post</b>\n"
                "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                "This forwarded post or link is not from my designated DB Channel. Please try again.",
                quote=True
            )
            continue

    string = f"get-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    try:
        await add_file(
            message.from_user.id, f_msg_id,
            f"Batch ({f_msg_id}\u2013{s_msg_id})", 0, link,
            kind="batch", end_msg_id=s_msg_id
        )
    except Exception as e:
        print(f"Failed to index batch record: {e}")
    reply_markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🖇️ Share URL", url=f'https://telegram.me/share/url?url={link}')]]
    )
    await second_message.reply_text(
        f"✅ <b>Batch Link Generated</b>\n"
        f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
        f"🔗 <b>Share Link:</b>\n<code>{link}</code>",
        quote=True,
        reply_markup=reply_markup
    )

# ================== Restricted Batch Command ================== #
async def rbatch(client: Client, message: Message):
    while True:
        try:
            first_message = await client.ask(
                text="🔐 <b>Restricted Batch — Step 1</b>\n"
                     "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                     "Forward the <b>first message</b> from DB Channel (with quotes) or send the channel post link.\n\n"
                     "<i>🚫 Send /cancel to abort current task.</i>",
                chat_id=message.from_user.id,
                filters=((filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")),
                timeout=60
            )
        except:
            return
        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply(
                "❌ <b>Invalid Post</b>\n"
                "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                "This forwarded post or link is not from my designated DB Channel. Please try again.",
                quote=True
            )
            continue

    while True:
        try:
            second_message = await client.ask(
                text="🔐 <b>Restricted Batch — Step 2</b>\n"
                     "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                     "Forward the <b>last message</b> from DB Channel (with quotes) or send the channel post link.\n\n"
                     "<i>🚫 Send /cancel to abort current task.</i>",
                chat_id=message.from_user.id,
                filters=((filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")),
                timeout=60
            )
        except:
            return
        s_msg_id = await get_message_id(client, second_message)
        if s_msg_id:
            break
        else:
            await second_message.reply(
                "❌ <b>Invalid Post</b>\n"
                "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                "This forwarded post or link is not from my designated DB Channel. Please try again.",
                quote=True
            )
            continue

    string = f"rget-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    try:
        await add_file(
            message.from_user.id, f_msg_id,
            f"Restricted Batch ({f_msg_id}\u2013{s_msg_id})", 0, link,
            kind="rbatch", end_msg_id=s_msg_id
        )
    except Exception as e:
        print(f"Failed to index restricted batch record: {e}")
    reply_markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🖇️ Share Restricted URL", url=f'https://telegram.me/share/url?url={link}')]]
    )
    await second_message.reply_text(
        f"✅ <b>Restricted Batch Link Generated</b>\n"
        f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
        f"🔗 <b>Restricted Link:</b>\n<code>{link}</code>",
        quote=True,
        reply_markup=reply_markup
    )

# ================== Genlink Command ================== #
async def link_generator(client: Client, message: Message):
    while True:
        try:
            channel_message = await client.ask(
                text="📤 <b>Single Link Generator</b>\n"
                     "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                     "Forward any message from DB Channel (with quotes) or send the channel post link.\n\n"
                     "<i>🚫 Send /cancel to abort current task.</i>",
                chat_id=message.from_user.id,
                filters=((filters.forwarded | (filters.text & ~filters.forwarded)) & ~filters.command("cancel")),
                timeout=60
            )
        except:
            return
        msg_id = await get_message_id(client, channel_message)
        if msg_id:
            break
        else:
            await channel_message.reply(
                "❌ <b>Invalid Post</b>\n"
                "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                "This forwarded post or link is not from my designated DB Channel. Please try again.",
                quote=True
            )
            continue

    base64_string = await encode(f"get-{msg_id * abs(client.db_channel.id)}")
    link = f"https://t.me/{client.username}?start={base64_string}"
    file_name, file_size, _ = get_file_details(channel_message)
    try:
        await add_file(message.from_user.id, msg_id, file_name, file_size, link, kind="single")
    except Exception as e:
        print(f"Failed to index file record: {e}")
    reply_markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🖇️ Share URL", url=f'https://telegram.me/share/url?url={link}')]]
    )
    await channel_message.reply_text(
        f"✅ <b>Link Generated Successfully</b>\n"
        f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
        f"🔗 <b>Share Link:</b>\n<code>{link}</code>",
        quote=True,
        reply_markup=reply_markup
    )

# ================== Cancel Command ================== #
@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command("cancel"))
async def cancel_process(client: Client, message: Message):
    user_id = message.from_user.id
    if user_id in ACTIVE_TASKS:
        task = ACTIVE_TASKS[user_id]
        task.cancel()
        del ACTIVE_TASKS[user_id]
        await message.reply_text(
            "✅ <b>Session Cancelled</b>\n"
            "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
            "Your ongoing process has been aborted successfully.",
            quote=True
        )
    else:
        await message.reply_text(
            "⚠️ <b>No Active Session</b>\n"
            "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
            "There is no active task to cancel.",
            quote=True
        )

# ================== Wrappers ================== #
@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command('genlink'))
async def handle_genlink(client: Client, message: Message):
    user_id = message.from_user.id
    task = asyncio.create_task(link_generator(client, message))
    ACTIVE_TASKS[user_id] = task
    try:
        await task
    except asyncio.CancelledError:
        pass
    finally:
        ACTIVE_TASKS.pop(user_id, None)

@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command('batch'))
async def handle_batch(client: Client, message: Message):
    user_id = message.from_user.id
    task = asyncio.create_task(batch(client, message))
    ACTIVE_TASKS[user_id] = task
    try:
        await task
    except asyncio.CancelledError:
        pass
    finally:
        ACTIVE_TASKS.pop(user_id, None)

@Bot.on_message(filters.private & filters.user(ADMINS) & filters.command('rbatch'))
async def handle_rbatch(client: Client, message: Message):
    user_id = message.from_user.id
    task = asyncio.create_task(rbatch(client, message))
    ACTIVE_TASKS[user_id] = task
    try:
        await task
    except asyncio.CancelledError:
        pass
    finally:
        ACTIVE_TASKS.pop(user_id, None)
