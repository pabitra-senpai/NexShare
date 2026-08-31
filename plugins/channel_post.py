import asyncio
from pyrogram import filters, Client
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import FloodWait
from bot import Bot
from config import ADMINS, CHANNEL_ID, DISABLE_CHANNEL_BUTTON
from helper_func import encode, get_file_details, esc
from database.database import add_file
from plugins.files import build_file_card

@Bot.on_message(filters.private & filters.user(ADMINS) & ~filters.command(['start','users','broadcast','batch','genlink','uptime','cancel','rbatch','restart','clean','id','files','file','setcmd']))
async def channel_post(client: Client, message: Message):
    if not (message.document or message.video or message.audio or message.voice or message.video_note or message.photo or message.animation or message.sticker):
        return

    reply_text = await message.reply_text("⏳ <b>Processing File…</b>\n\nIndexing your upload, please wait.", quote=True)
    try:
        post_message = await message.copy(chat_id=client.db_channel.id, disable_notification=True)
    except FloodWait as e:
        await asyncio.sleep(e.value)
        post_message = await message.copy(chat_id=client.db_channel.id, disable_notification=True)
    except Exception as e:
        print(e)
        await reply_text.edit_text(
            "✗ <b>Something Went Wrong</b>\n\nThe file couldn't be indexed.\n\n"
            "<blockquote>Please try uploading it again.</blockquote>"
        )
        return

    converted_id = post_message.id * abs(client.db_channel.id)
    string = f"get-{converted_id}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"

    file_name, file_size, _ = get_file_details(message)
    file_db_id = None
    try:
        file_db_id = await add_file(message.from_user.id, post_message.id, file_name, file_size, link, kind="single")
    except Exception as e:
        print(f"Failed to index file record: {e}")

    if file_db_id is not None:
        record = {"kind": "single", "file_name": file_name, "file_size": file_size, "link": link}
        text, reply_markup = build_file_card(record, file_db_id, heading="File Indexed")
    else:
        # Indexing failed, so there's no DB record to attach Get File /
        # Revoke to — fall back to a plain share-link message.
        text = (
            "✓ <b>File Indexed</b>\n\n"
            f"📄 <b>File:</b> <code>{esc(file_name)}</code>\n"
            f"🔗 <b>Share Link:</b>\n<code>{link}</code>\n\n"
            "<blockquote>Anyone with this link can retrieve the file.</blockquote>"
        )
        reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🖇️ Share URL", url=f'https://telegram.me/share/url?url={link}')]])

    await reply_text.edit(text, reply_markup=reply_markup, disable_web_page_preview=True)

    if not DISABLE_CHANNEL_BUTTON:
        # The DB channel copy keeps a plain Share-URL button only — Get
        # File / Revoke stay out of the storage channel itself.
        channel_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🖇️ Share URL", url=f'https://telegram.me/share/url?url={link}')]])
        await post_message.edit_reply_markup(channel_markup)


@Bot.on_message(filters.channel & filters.incoming & filters.chat(CHANNEL_ID))
async def new_post(client: Client, message: Message):
    if DISABLE_CHANNEL_BUTTON:
        return

    converted_id = message.id * abs(client.db_channel.id)
    string = f"get-{converted_id}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🖇️ Share URL", url=f'https://telegram.me/share/url?url={link}')]])
    try:
        await message.edit_reply_markup(reply_markup)
    except Exception as e:
        print(e)
        pass
        
