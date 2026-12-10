import os, asyncio, humanize
from pyrogram import Client, filters, __version__
from pyrogram.enums import ParseMode
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import FloodWait, UserIsBlocked, InputUserDeactivated

from bot import Bot
from config import (
    ADMINS, CUSTOM_CAPTION, DELIVERY_STICKER, DISABLE_CHANNEL_BUTTON,
    FILE_AUTO_DELETE, FORCE_MSG, LOGGER, MAX_BATCH_SIZE, POWERED_BY,
    PROTECT_CONTENT, START_IMAGE, START_MSG,
)

logger = LOGGER(__name__)
from helper_func import subscribed, encode, decode, get_messages, esc
from database.database import add_user, del_user, count_users, get_user_ids, present_user

file_auto_delete = humanize.naturaldelta(FILE_AUTO_DELETE)

# asyncio only keeps a WEAK reference to tasks created via
# asyncio.create_task(). If nothing else holds a strong reference, the
# event loop's garbage collector can silently cancel a task before it
# finishes — which is exactly what was happening to delete_files():
# the "Temporary Delivery" message would show up, but the 5-minute
# auto-delete task could vanish before ever running. Keeping tasks in
# this set (and dropping them only once they're actually done) keeps
# them alive for their full lifetime.
_background_tasks: set[asyncio.Task] = set()


def schedule_delete_files(messages, client, k):
    task = asyncio.create_task(delete_files(messages, client, k))
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    return task

@Bot.on_message(filters.command('start') & filters.private & subscribed)
async def start_command(client: Client, message: Message):
    id = message.from_user.id
    if not await present_user(id):
        try:
            await add_user(id)
        except:
            pass
    text = message.text
    if len(text) > 7:
        try:
            base64_string = text.split(" ", 1)[1]
        except:
            return
        string = await decode(base64_string)
        argument = string.split("-")

        if string.startswith("rget-"):
            if len(argument) == 3:
                try:
                    start = int(int(argument[1]) / abs(client.db_channel.id))
                    end = int(int(argument[2]) / abs(client.db_channel.id))
                except:
                    return
                if start <= end:
                    ids = range(start, end + 1)
                else:
                    ids = []
                    i = start
                    while True:
                        ids.append(i)
                        i -= 1
                        if i < end:
                            break
            elif len(argument) == 2:
                try:
                    ids = [int(int(argument[1]) / abs(client.db_channel.id))]
                except:
                    return

            temp_msg = await message.reply("⏳ <b>Processing Request…</b>\n\nFetching your file, please wait.")
            try:
                messages = await get_messages(client, ids)
            except:
                await message.reply_text(
                    "✗ <b>Something Went Wrong</b>\n\nWe couldn't retrieve your file right now.\n\n"
                    "<blockquote>Please try the link again in a moment.</blockquote>"
                )
                return
            await temp_msg.delete()

            sent_msgs = []

            for msg in messages:
                if bool(CUSTOM_CAPTION) & bool(msg.document):
                    caption = CUSTOM_CAPTION.format(previouscaption="" if not msg.caption else msg.caption.html,
                                                    filename=msg.document.file_name)
                else:
                    caption = "" if not msg.caption else msg.caption.html

                if DISABLE_CHANNEL_BUTTON:
                    reply_markup = msg.reply_markup
                else:
                    reply_markup = None

                try:
                    sent_msg = await msg.copy(chat_id=message.from_user.id, caption=caption, parse_mode=ParseMode.HTML,
                                                 reply_markup=reply_markup, protect_content=True)
                    sent_msgs.append(sent_msg)
                except FloodWait as e:
                    await asyncio.sleep(e.value)
                    sent_msg = await msg.copy(chat_id=message.from_user.id, caption=caption,
                                                 parse_mode=ParseMode.HTML, reply_markup=reply_markup,
                                                 protect_content=True)
                    sent_msgs.append(sent_msg)
                except:
                    pass

            if not sent_msgs:
                await message.reply_text(
                    "✗ <b>File Unavailable</b>\n\n"
                    "<blockquote>This link has been revoked or the file no longer exists.</blockquote>"
                )
                return

            try:
                await client.send_sticker(chat_id=message.from_user.id,
                                          sticker="CAACAgUAAxkBAAEENo9qFzv_rO_ci4MhqJzZeURmBj3dqwACTRgAAugZAVQvdOuH1naTEDsE")
            except:
                pass

            k = await client.send_message(
                chat_id=message.from_user.id,
                text=(
                    "⏳ <b>Temporary Delivery</b>\n\n"
                    f"⏰ <b>Expires in:</b> <code>{esc(file_auto_delete)}</code>\n\n"
                    "<blockquote>⚠️ Save this file to your <b>Saved Messages</b> or download it quickly before it disappears!</blockquote>"
                )
            )

            schedule_delete_files(sent_msgs, client, k)
            return

        elif len(argument) == 3:
            try:
                start = int(int(argument[1]) / abs(client.db_channel.id))
                end = int(int(argument[2]) / abs(client.db_channel.id))
                # Fix: Handle division by zero or channel ID issue gracefully
            except:
                return
            if start <= end:
                ids = range(start, end + 1)
            else:
                ids = []
                i = start
                while True:
                    ids.append(i)
                    i -= 1
                    if i < end:
                        break
        elif len(argument) == 2:
            try:
                ids = [int(int(argument[1]) / abs(client.db_channel.id))]
            except:
                return
        temp_msg = await message.reply("⏳ <b>Processing Request…</b>\n\nFetching your file, please wait.")
        try:
            messages = await get_messages(client, ids)
        except:
            await message.reply_text(
                "✗ <b>Something Went Wrong</b>\n\nWe couldn't retrieve your file right now.\n\n"
                "<blockquote>Please try the link again in a moment.</blockquote>"
            )
            return
        await temp_msg.delete()

        sent_msgs = []

        for msg in messages:
            if bool(CUSTOM_CAPTION) & bool(msg.document):
                caption = CUSTOM_CAPTION.format(previouscaption="" if not msg.caption else msg.caption.html,
                                                filename=msg.document.file_name)
            else:
                caption = "" if not msg.caption else msg.caption.html

            if DISABLE_CHANNEL_BUTTON:
                reply_markup = msg.reply_markup
            else:
                reply_markup = None

            try:
                sent_msg = await msg.copy(chat_id=message.from_user.id, caption=caption, parse_mode=ParseMode.HTML,
                                             reply_markup=reply_markup, protect_content=PROTECT_CONTENT)
                sent_msgs.append(sent_msg)
            except FloodWait as e:
                await asyncio.sleep(e.value)
                sent_msg = await msg.copy(chat_id=message.from_user.id, caption=caption,
                                             parse_mode=ParseMode.HTML, reply_markup=reply_markup,
                                             protect_content=PROTECT_CONTENT)
                sent_msgs.append(sent_msg)
            except:
                pass

        if not sent_msgs:
            await message.reply_text(
                "✗ <b>File Unavailable</b>\n\n"
                "<blockquote>This link has been revoked or the file no longer exists.</blockquote>"
            )
            return

        try:
            await client.send_sticker(chat_id=message.from_user.id,
                                      sticker="CAACAgUAAxkBAAEENo9qFzv_rO_ci4MhqJzZeURmBj3dqwACTRgAAugZAVQvdOuH1naTEDsE")
        except:
            pass

        k = await client.send_message(
            chat_id=message.from_user.id,
            text=(
                "⏳ <b>Temporary Delivery</b>\n\n"
                f"⏰ <b>Expires in:</b> <code>{esc(file_auto_delete)}</code>\n\n"
                "<blockquote>⚠️ Save this file to your <b>Saved Messages</b> or download it quickly before it disappears!</blockquote>"
            )
        )
        schedule_delete_files(sent_msgs, client, k)
        return
    else:
        reply_markup = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("💖 Updates", url="https://t.me/Nex_Botz"),
                    InlineKeyboardButton("😎 About", callback_data="about")
                ],
                [
                    InlineKeyboardButton("🆘 Help", callback_data="help"),
                    InlineKeyboardButton("📜 Commands", callback_data="commands")
                ]
            ]
        )
        await message.reply_photo(
            photo=START_IMAGE,
            caption=START_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=reply_markup,
            quote=False
        )
        return

@Bot.on_message(filters.command('start') & filters.private)
async def not_joined(client: Client, message: Message):
    buttons = [
        [
            InlineKeyboardButton(text="📢 Join Channel", url=client.invitelink)
        ]
    ]
    try:
        buttons.append(
            [
                InlineKeyboardButton(
                    text='🔄 Try Again',
                    url=f"https://t.me/{client.username}?start={message.command[1]}"
                )
            ]
        )
    except IndexError:
        pass

    await message.reply(
        text=FORCE_MSG.format(
            first=message.from_user.first_name,
            last=message.from_user.last_name,
            username=None if not message.from_user.username else '@' + message.from_user.username,
            mention=message.from_user.mention,
            id=message.from_user.id
        ),
        reply_markup=InlineKeyboardMarkup(buttons),
        quote=False,
        disable_web_page_preview=True
    )

@Bot.on_message(filters.command("users") & filters.private)
async def get_users(client: Bot, message: Message):
    msg = await message.reply_text(
        "⏳ <b>Preparing Database Statistics…</b>", quote=False)

    total = await count_users()

    await msg.edit(
        "📊 <b>Nex Share — Database Stats</b>\n\n"
        f"👥 <b>Total Users:</b> <code>{total}</code>\n"
        "🟢 <b>Bot Status:</b> <code>Active</code>\n"
        "🧠 <b>Database:</b> <code>MongoDB</code>"
    )

BROADCAST_PAGE = 100


@Bot.on_message(filters.private & filters.command('broadcast') & filters.user(ADMINS))
async def send_text(client: Bot, message: Message):
    if not message.reply_to_message:
        msg = await message.reply(
            "⚠ <b>Action Required</b>\n\n"
            "Reply to any message with <code>/broadcast</code> to send it to all users. 🔊",
            quote=False,
        )
        await asyncio.sleep(8)
        await msg.delete()
        return

    broadcast_msg = message.reply_to_message
    status_msg = await message.reply(
        "⏳ <b>Broadcasting Message…</b>\n\nSending to all users, please wait.", quote=False
    )
    total = successful = blocked = deleted = unsuccessful = 0
    skip = 0

    # Page through users instead of materialising the entire collection, and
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
            await status_msg.edit_text(
                f"⏳ <b>Broadcasting…</b>\n\n"
                f"👥 <b>Processed:</b> <code>{total}</code>\n"
                f"✓ <b>Sent:</b> <code>{successful}</code>"
            )
            await asyncio.sleep(0.5)

    await status_msg.edit_text(
        "🎯 <b>Broadcast Completed</b>\n\n"
        f"👥 <b>Total Target:</b> <code>{total}</code>\n"
        f"✓ <b>Successful:</b> <code>{successful}</code>\n"
        f"🚫 <b>Blocked:</b> <code>{blocked}</code>\n"
        f"🚮 <b>Deleted Accounts:</b> <code>{deleted}</code>\n"
        f"⚠️ <b>Failed/Other:</b> <code>{unsuccessful}</code>"
    )

async def delete_files(messages, client, k):
    await asyncio.sleep(FILE_AUTO_DELETE)
    for msg in messages:
        try:
            await client.delete_messages(chat_id=msg.chat.id, message_ids=[msg.id])
        except Exception as e:
            print(f"The Attempt to Delete The Media {msg.id} Was Unsuccessful: {e}")
    await k.edit_text(
        "✓ <b>Files Deleted</b>\n\n"
        "Your files have been automatically removed for security. 🔐"
    )
    
