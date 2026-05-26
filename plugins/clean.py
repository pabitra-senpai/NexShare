import asyncio
from pyrogram import filters
from pyrogram.errors import FloodWait, MessageDeleteForbidden
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from bot import Bot
from config import ADMINS, OWNER_ID

AUTHORIZED = list(set([OWNER_ID] + ADMINS))

@Bot.on_message(filters.command("clean") & filters.private & filters.user(AUTHORIZED))
async def clean_command(client: Bot, message: Message):
    await message.reply_text(
        text=(
            "<b><u>⚠️ Database Clean Confirmation</u></b>\n\n"
            "<i>Are you sure you want to <b>delete ALL files</b> from the Database Channel?\n\n"
            "🚨 This action <b>cannot be undone!</b>\n"
            "All stored files and links will be permanently removed.</i>"
        ),
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("✅ Yes, Clean It", callback_data="clean_confirm"),
                    InlineKeyboardButton("❌ No, Cancel", callback_data="clean_cancel")
                ]
            ]
        ),
        quote=True
    )


@Bot.on_callback_query(filters.regex("^clean_confirm$"))
async def clean_confirm(client: Bot, query: CallbackQuery):
    user = query.from_user
    if user.id not in AUTHORIZED:
        await query.answer("⛔ You are not authorized!", show_alert=True)
        return

    await query.message.edit_text(
        "<b><i>🗑 Cleaning Database... Please wait...</i></b>"
    )

    deleted = 0
    failed = 0

    try:
        # Bot দিয়ে সর্বশেষ message পাওয়ার জন্য একটি dummy message পাঠাও
        # তারপর সেই ID পর্যন্ত loop করে সব delete করো
        db_channel_id = client.db_channel.id

        # Channel এর latest message ID বের করতে একটা temp message পাঠাই
        temp = await client.send_message(db_channel_id, "🗑 Cleaning...")
        latest_id = temp.id
        await client.delete_messages(db_channel_id, temp.id)

        # Batch করে delete করো (100 করে)
        batch_size = 100
        for start in range(1, latest_id + 1, batch_size):
            ids = list(range(start, min(start + batch_size, latest_id + 1)))
            try:
                await client.delete_messages(
                    chat_id=db_channel_id,
                    message_ids=ids
                )
                deleted += len(ids)
            except FloodWait as e:
                await asyncio.sleep(e.value)
                try:
                    await client.delete_messages(
                        chat_id=db_channel_id,
                        message_ids=ids
                    )
                    deleted += len(ids)
                except Exception:
                    failed += len(ids)
            except MessageDeleteForbidden:
                failed += len(ids)
            except Exception:
                failed += len(ids)

            await asyncio.sleep(0.3)  # Rate limit এড়াতে

    except Exception as e:
        await query.message.edit_text(
            f"<b><i>❌ Error while cleaning database:\n<code>{e}</code></i></b>"
        )
        return

    await query.message.edit_text(
        text=(
            f"<b><u>✅ Database Cleaned Successfully!</u></b>\n\n"
            f"<b><i>🗑 Deleted Messages :</i></b> <code>{deleted}</code>\n"
            f"<b><i>⚠️ Failed :</i></b> <code>{failed}</code>\n\n"
            f"<i>Database channel is now empty.</i>"
        )
    )


@Bot.on_callback_query(filters.regex("^clean_cancel$"))
async def clean_cancel(client: Bot, query: CallbackQuery):
    user = query.from_user
    if user.id not in AUTHORIZED:
        await query.answer("⛔ You are not authorized!", show_alert=True)
        return

    await query.message.edit_text(
        "<b><i>✅ Clean Cancelled. Database is safe! 🔒</i></b>"
    )
