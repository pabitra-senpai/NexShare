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

        # ✅ edit_caption — image থাকবে, শুধু caption বদলাবে
        await query.message.edit_caption(
            caption=(
                f"<b>🤖 <i>Mʏ Nᴀᴍᴇ :</i></b> "
                f"<a href='https://t.me/{bot_username}'><b><i>{bot_username}</i></b></a>\n"
                f"<b>📝 <i>Lᴀɴɢᴜᴀɢᴇ :</i></b> "
                f"<a href='https://python.org'><b><i>Pʏᴛʜᴏɴ 3</i></b></a>\n"
                f"<b>📚 <i>Lɪʙʀᴀʀʏ :</i></b> "
                f"<a href='https://pyrogram.org'><b><i>Pʏʀᴏɢʀᴀᴍ {__version__}</i></b></a>\n"
                f"<b>🚀 <i>Sᴇʀᴠᴇʀ :</i></b> "
                f"<a href='https://render.com'><b><i>Rᴇɴᴅᴇʀ</i></b></a>\n"
                f"<b>📢 <i>Cʜᴀɴɴᴇʟ :</i></b> "
                f"<a href='https://t.me/AnidubflixHouse'><b><i>Aɴɪᴅᴜʙғʟɪx Hᴏᴜsᴇ</i></b></a>\n"
                f"<b>🧑‍💻 <i>Dᴇᴠᴇʟᴏᴘᴇʀ :</i></b> "
                f"<a href='tg://user?id={OWNER_ID}'><b><i>𝗦𝗮𝗯𝗶𝘁𝗼ᶜʰᵃⁿ</i></b></a>"
            ),
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("🔒 Cʟᴏꜱᴇ", callback_data="close"),
                        InlineKeyboardButton("⬅️ Bᴀᴄᴋ", callback_data="back")
                    ]
                ]
            ),
        )

    elif data == "back":
        reply_markup = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("💖 Uᴘᴅᴀᴛᴇs", url="https://t.me/NeonFiles"),
                    InlineKeyboardButton("😎 Aʙᴏᴜᴛ", callback_data="about")
                ]
            ]
        )
        # ✅ edit_caption — image থাকবে, caption বদলাবে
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
