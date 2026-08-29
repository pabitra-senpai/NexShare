import math
from pyrogram import filters, Client
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot import Bot
from config import ADMINS
from helper_func import humanbytes, esc
from database.database import get_user_files, get_file_record, delete_file_record

PER_PAGE = 10
BUTTONS_PER_ROW = 4


def truncate(name: str, max_len: int = 28) -> str:
    name = name or "Unknown"
    if len(name) <= max_len:
        return name
    return name[: max_len - 3].rstrip() + "..."


def kind_label(kind: str) -> str:
    return {"single": "", "batch": "📦 ", "rbatch": "🔐 "}.get(kind, "")


async def build_files_view(user_id: int, page: int):
    skip = (page - 1) * PER_PAGE
    files, total = await get_user_files(user_id, skip, PER_PAGE)
    total_pages = max(1, math.ceil(total / PER_PAGE))

    lines = [
        "📦 <b>Your Generated Links</b>",
        f"🗂 <b>Total:</b> <code>{total}</code>",
        "",
    ]
    keyboard = []

    if files:
        lines.append("Tap a number to reopen that link.")
        lines.append("")
        row = []
        for idx, f in enumerate(files, start=1):
            size_txt = f" ({humanbytes(f.get('file_size'))})" if f.get("file_size") else ""
            lines.append(f"{idx}. {kind_label(f.get('kind'))}{esc(truncate(f.get('file_name')))}{esc(size_txt)}")
            row.append(InlineKeyboardButton(str(idx), callback_data=f"flopen_{f['_id']}_{page}"))
            if len(row) == BUTTONS_PER_ROW:
                keyboard.append(row)
                row = []
        if row:
            keyboard.append(row)
        lines.append("")
        lines.append(f"<blockquote>Page {page}/{total_pages} • Showing {len(files)} of {total}</blockquote>")
    else:
        lines.append("You haven't generated any links yet.")
        lines.append("")
        lines.append("<blockquote>Use /genlink, /batch, /rbatch, or just send a file.</blockquote>")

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


@Bot.on_callback_query(filters.regex(r"^flopen_([a-fA-F0-9]+)_(\d+)$") & filters.user(ADMINS))
async def files_open(client: Client, query: CallbackQuery):
    file_db_id, page = query.matches[0].group(1), int(query.matches[0].group(2))
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    text = (
        f"🔗 <b>{kind_label(record.get('kind'))}{esc(record.get('file_name') or 'File')}</b>\n\n"
        f"<code>{record['link']}</code>"
    )
    keyboard = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🖇️ Share URL", url=f"https://telegram.me/share/url?url={record['link']}")],
            [
                InlineKeyboardButton("🗑 Remove From List", callback_data=f"fldel_{file_db_id}_{page}"),
                InlineKeyboardButton("⬅️ Back", callback_data=f"flpage_{page}"),
            ],
        ]
    )
    await query.message.edit_text(text, reply_markup=keyboard, disable_web_page_preview=True)
    await query.answer()


@Bot.on_callback_query(filters.regex(r"^fldel_([a-fA-F0-9]+)_(\d+)$") & filters.user(ADMINS))
async def files_delete(client: Client, query: CallbackQuery):
    file_db_id, page = query.matches[0].group(1), int(query.matches[0].group(2))
    record = await get_file_record(file_db_id)
    if not record or record.get("added_by") != query.from_user.id:
        return await query.answer("Not found.", show_alert=True)

    await delete_file_record(file_db_id)
    await query.answer("Removed from your list. (The link itself still works — this only forgets it.)", show_alert=True)
    text, markup = await build_files_view(query.from_user.id, page)
    await query.message.edit_text(text, reply_markup=markup, disable_web_page_preview=True)


@Bot.on_callback_query(filters.regex(r"^noop$"))
async def noop_cb(client: Client, query: CallbackQuery):
    await query.answer()
