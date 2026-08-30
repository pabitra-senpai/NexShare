from pyrogram import filters, enums
from pyrogram.types import Message
from bot import Bot
from helper_func import esc

@Bot.on_message(filters.command("id") & filters.private)
async def showid(client, message: Message):
    chat_type = message.chat.type

    if chat_type == enums.ChatType.PRIVATE:
        user = message.from_user
        username = f"@{user.username}" if user.username else "<i>Not set</i>"
        full_name = esc(" ".join(filter(None, [user.first_name, user.last_name])))

        text = (
            "🆔 <b>Your Telegram Info</b>\n\n"
            f"<b>Name:</b> {full_name}\n"
            f"<b>Username:</b> {username}\n"
            f"<b>User ID:</b> <code>{user.id}</code>\n\n"
            "<blockquote>Share your User ID with the admin if they ask for it.</blockquote>"
        )
        await message.reply_text(text, quote=True)
        
