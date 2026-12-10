import math
import asyncio
from pyrogram import filters, Client
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import FloodWait

from bot import Bot
from config import ADMINS, PROTECT_CONTENT
from helper_func import humanbytes, esc, get_messages
from database.database import get_user_files, get_file_record, delete_file_record

PER_PAGE = 10
BUTTONS_PER_ROW = 4

KIND_NOTES = {
    "batch": "Anyone with this link can retrieve every post in the batch.",
    "rbatch": "Files delivered from this link are protected from forwarding or saving.",
}
DEFAULT_NOTE = "Anyone with this link can retrieve the file."


def truncate(name: str, max_len: int = 28) -> str:
    name = name or "Unknown"
    if len(name) <= max_len:
        return name
    return name[: max_len - 3].rstrip() + "..."


def kind_label(kind: str) -> str:
    return {"single": "", "batch": "📦 ", "rbatch": "🔐 "}.get(kind, "")


def id_range(start: int, end: int):
    """
    Expands a (start, end) DB-channel message-id pair into the full
    list of ids in between — same forward/backward logic used when a
    batch link is redeemed in plugins/start.py, so single/batch/rbatch
    records can all be resolved to real message ids the same way.
    """
    if start == end:
        return [start]
    if start < end:
        return list(range(start, end + 1))
    return list(range(start, end - 1, -1))


def build_file_card(record: dict, file_db_id, heading: str = "File Details"):
    """
    Renders the file-detail message + 4-button keyboard (Get File,
    Share, Revoke, Close). Shared by channel_post.py's post-upload
    confirmation and by /files' number buttons, so both surfaces look
    and behave identically.
    """
    size_line = (
        f"\n📦 <b>Size:</b> <code>{humanbytes(record.get('file_size'))}</code>"
        if record.get("file_size") else ""
    )
    note = KIND_NOTES.get(record.get("kind"), DEFAULT_NOTE)
    text = (
        f"✓ <b>{kind_label(record.get('kind'))}{heading}</b>\n\n"
        f"📄 <b>File:</b> <code>{esc(record.get('file_name') or 'File')}</code>{size_line}\n"
        f"🔗 <b>Share Link:</b>\n<code>{record.get('link', '')}</code>\n\n"
        f"<blockquote>{note}</blockquote>"
    )
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("📂 Get File", callback_data=f"flget_{file_db_id}"),
                InlineKeyboardButton("🖇️ Share", url=f"https://telegram.me/share/url?url={record.get('link', '')}"),
            ],
            [
                InlineKeyboardButton("🗑 Revoke", callback_data=f"flrevoke_{file_db_id}"),
                InlineKeyboardButton("❌ Close", callback_data="close"),
            ],
        ]
    )
    return text, keyboard


async def build_files_view(user_id: int, page: int):
    page = max(page, 1)
    skip = (page - 1) * PER_PAGE
    files, total = await get_user_files(user_id, skip, PER_PAGE)
    total_pages = max(1, math.ceil(total / PER_PAGE))

    # If the requested page no longer exists (e.g. the last item on the
    # last page was just revoked/removed), clamp back into range and
    # re-fetch instead of rendering an empty page while total > 0.
    if page > total_pages:
        page = total_pages
        skip = (page - 1) * PER_PAGE
        files, total = await get_user_files(user_id, skip, PER_PAGE)

    lines = [
        "📦 <b>Your Generated Links</b>",
        f"🗂 <b>Total:</b> <code>{total}</code>",
        "",
    ]
    keyboard = []

    if total == 0:
        lines.append("You haven't generated any links yet.")
        lines.append("")
        lines.append("<blockquote>Use /genlink, /batch, /rbatch, or just send a file.</blockquote>")
    else:
        lines.append("Tap a number to reopen that link.")
        lines.append("")
        row = []
        for idx, f in enumerate(files, start=1):
            size_txt = f" ({humanbytes(f.get('file_size'))})" if f.get("file_size") else ""
            lines.append(f"{idx}. {kind_label(f.get('kind'))}{esc(truncate(f.get('file_name')))}{esc(size_txt)}")
            row.append(InlineKeyboardButton(str(idx), callback_data=f"flopen_{f['_id']}"))
            if len(row) == BUTTONS_PER_ROW:
                keyboard.append(row)
                row = []
        if row:
            keyboard.append(row)
        lines.append("")
        lines.append(f"<blockquote>Page {page}/{total_pages} • Showing {len(files)} of {total}</blockquote>")

    if total > PER_PAGE:
        keyboard.append(
            [
                InlineKeyboardButton("◀ Prev", callback_data=f"flpage_{page - 1}" if page > 1 else "noop"),
                InlineKeyboardButton(f"{page}/{total_pages}", callback_data="noop"),
                InlineKeyboardButton(
                    "Next ▶", callback_data=f"flpage_{page + 1}" if total > page * PER_PAGE else "noop"
                ),
            ]
        )
    keyboard.append([InlineKeyboardButton("❌ Close", callback_data="close")])

    return "\n".join(lines), InlineKeyboardMarkup(keyboard)


@Bot.on_message(filters.command(["files", "file"]) & filters.private & filters.user(ADMINS))
async def files_command(client: Client, message: Message):
    text, markup = await build_files_view(message.from_user.id, 1)
    await message.reply_text(text, reply_markup=markup, quote=True, disable_web_page_preview=True)


@Bot.on_callback_query(filters.regex(r"^flpage_(\d+)$") & filters.user(ADMINS))
async def files_paginate(client: Client, query: CallbackQuery):
    page = int(query.matches[0].group(1))
    text, markup = await build_files_view(query.from_user.id, page)
    await query.message.edit_text(text, reply_markup=markup, disable_web_page_preview=True)
    await query.answer()


@Bot.on_callback_query(filters.regex(r"^flopen_([a-fA-F0-9]+)$") & filters.user(ADMINS))
async def files_open(client: Client, query: CallbackQuery):
    file_db_id = query.matches[0].group(1)
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    text, keyboard = build_file_card(record, file_db_id, heading="File Details")
    await query.message.edit_text(text, reply_markup=keyboard, disable_web_page_preview=True)
    await query.answer()


@Bot.on_callback_query(filters.regex(r"^flget_([a-fA-F0-9]+)$") & filters.user(ADMINS))
async def files_get(client: Client, query: CallbackQuery):
    file_db_id = query.matches[0].group(1)
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    ids = id_range(record["msg_id"], record.get("end_msg_id") or record["msg_id"])
    await query.answer(f"Sending {len(ids)} file(s)…")

    try:
        messages = await get_messages(client, ids)
    except Exception:
        await client.send_message(
            query.from_user.id,
            "✗ <b>Something Went Wrong</b>\n\n"
            "<i>Couldn't fetch the file(s) — they may already have been deleted from the DB channel.</i>"
        )
        return

    # Restricted-batch links are meant to be non-forwardable; keep that
    # guarantee when resending too. Everything else follows the global
    # PROTECT_CONTENT setting.
    protect = True if record.get("kind") == "rbatch" else PROTECT_CONTENT

    sent_any = False
    for msg in messages:
        try:
            await msg.copy(chat_id=query.from_user.id, protect_content=protect)
            sent_any = True
        except FloodWait as e:
            await asyncio.sleep(e.value)
            try:
                await msg.copy(chat_id=query.from_user.id, protect_content=protect)
                sent_any = True
            except Exception:
                pass
        except Exception:
            pass

    if not sent_any:
        await client.send_message(
            query.from_user.id,
            "✗ <b>Something Went Wrong</b>\n\n<i>None of the file(s) could be sent.</i>"
        )


@Bot.on_callback_query(filters.regex(r"^flrevoke_([a-fA-F0-9]+)$") & filters.user(ADMINS))
async def files_revoke_confirm(client: Client, query: CallbackQuery):
    file_db_id = query.matches[0].group(1)
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    text = (
        "⚠️ <b>Confirm Revoke</b>\n\n"
        f"{kind_label(record.get('kind'))}<code>{esc(record.get('file_name') or 'File')}</code>\n\n"
        "<blockquote>This permanently deletes the underlying file(s) from the DB channel — "
        "the link will stop working for everyone. This cannot be undone.</blockquote>"
    )
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("✓ Yes, Revoke", callback_data=f"flrevyes_{file_db_id}"),
                InlineKeyboardButton("✗ Cancel", callback_data=f"flopen_{file_db_id}"),
            ]
        ]
    )
    await query.message.edit_text(text, reply_markup=keyboard, disable_web_page_preview=True)
    await query.answer()


@Bot.on_callback_query(filters.regex(r"^flrevyes_([a-fA-F0-9]+)$") & filters.user(ADMINS))
async def files_revoke(client: Client, query: CallbackQuery):
    file_db_id = query.matches[0].group(1)
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    ids = id_range(record["msg_id"], record.get("end_msg_id") or record["msg_id"])

    deleted_ok = True
    for i in range(0, len(ids), 100):  # Telegram allows up to 100 ids per delete_messages call
        chunk = ids[i:i + 100]
        try:
            await client.delete_messages(chat_id=client.db_channel.id, message_ids=chunk)
        except FloodWait as e:
            await asyncio.sleep(e.value)
            try:
                await client.delete_messages(chat_id=client.db_channel.id, message_ids=chunk)
            except Exception:
                deleted_ok = False
        except Exception:
            deleted_ok = False

    await delete_file_record(file_db_id)

    close_kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Close", callback_data="close")]])
    if deleted_ok:
        await query.message.edit_text(
            "✓ <b>Revoked</b>\n\n<blockquote>The file has been deleted and the link no longer works.</blockquote>",
            reply_markup=close_kb,
        )
    else:
        await query.message.edit_text(
            "⚠️ <b>Removed From Index</b>\n\n"
            "<blockquote>Some parts may already have been deleted from the channel.</blockquote>",
            reply_markup=close_kb,
        )
    await query.answer()


@Bot.on_callback_query(filters.regex(r"^noop$"))
async def noop_cb(client: Client, query: CallbackQuery):
    await query.answer()
    
