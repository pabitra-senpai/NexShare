from pyrogram import filters, __version__
from bot import Bot
from config import OWNER_ID, START_MSG, START_IMAGE
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

@Bot.on_callback_query(filters.regex("^(about|back|close)$"))
async def cb_handler(client: Bot, query: CallbackQuery):
    data = query.data
    user = query.from_user or query.message.from_user

    if data == "about":
        bot_username = client.username or "NeonFilesBot"

        await query.message.edit_caption(
            caption=(
                f"🤖 <b>Bot Specification</b>\n"
                f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                f"🏷 <b>Bot Name:</b>   <a href='https://t.me/{bot_username}'><b>{bot_username}</b></a>\n"
                f"📝 <b>Language:</b>   <a href='https://python.org'><b>Python 3</b></a>\n"
                f"📚 <b>Library:</b>    <a href='https://pyrogram.org'><b>Pyrogram {__version__}</b></a>\n"
                f"🚀 <b>Server:</b>     <a href='https://render.com'><b>Render</b></a>\n"
                f"📢 <b>Channel:</b>    <a href='https://t.me/AnidubflixHouse'><b>Anidubflix House</b></a>\n"
                f"🧑‍💻 <b>Developer:</b>  <a href='tg://user?id={OWNER_ID}'><b>Sabitoᶜʰᵃⁿ</b></a>"
            ),
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("🔒 Close", callback_data="close"),
                        InlineKeyboardButton("⬅️ Back", callback_data="back")
                    ]
                ]
            ),
        )

    elif data == "back":
        reply_markup = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("💖 Updates", url="https://t.me/NeonFiles"),
                    InlineKeyboardButton("😎 About", callback_data="about")
                ]
            ]
        )
        await query.message.edit_caption(
            caption=START_MSG.format(
                first=user.first_name,
                last=user.last_name,
                username=None if not user.username else '@' + user.username,
                mention=user.mention,
                id=user.id
            ),
            reply_markup=reply_markup
        )

    elif data == "close":
        await query.message.delete()
        try:
            await query.message.reply_to_message.delete()
        except:
            pass
