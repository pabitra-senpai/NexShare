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
                f"<b>🤖 <i>My Name :</i></b> "
                f"<a href='https://t.me/{bot_username}'><b><i>{bot_username}</i></b></a>\n"
                f"<b>📝 <i>Language :</i></b> "
                f"<a href='https://python.org'><b><i>Python 3</i></b></a>\n"
                f"<b>📚 <i>Library :</i></b> "
                f"<a href='https://pyrogram.org'><b><i>Pyrogram {__version__}</i></b></a>\n"
                f"<b>🚀 <i>Server :</i></b> "
                f"<a href='https://render.com'><b><i>Render</i></b></a>\n"
                f"<b>📢 <i>Channel :</i></b> "
                f"<a href='https://t.me/AnidubflixHouse'><b><i>Anidubflix House</i></b></a>\n"
                f"<b>🧑‍💻 <i>Developer :</i></b> "
                f"<a href='tg://user?id={OWNER_ID}'><b><i>Sabitoᶜʰᵃⁿ</i></b></a>"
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
