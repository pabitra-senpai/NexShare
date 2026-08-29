from pyrogram import filters, __version__
from bot import Bot
from config import OWNER_ID, ADMINS, START_MSG, START_IMAGE
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

HELP_TEXT = (
    "🆘 <b>How To Use</b>\n"
    "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
    "• Tap a share link you were sent — the bot delivers the file straight to this chat.\n"
    "• Delivered files auto-delete after a while, so save or forward them quickly.\n"
    "• If a link says you need to join a channel first, tap <b>📢 Join Channel</b>, then hit the link again.\n\n"
    "<i>Tap 📜 Commands below to see everything the bot can do.</i>"
)

# (command, description) — shown to everyone
USER_COMMANDS = [
    ("start", "Start the bot / open a shared link"),
    ("users", "View bot statistics"),
    ("uptime", "Check bot uptime & latency"),
    ("id", "Get your Telegram user/chat ID"),
]

# Shown only when the caller is in ADMINS
ADMIN_COMMANDS = [
    ("genlink", "Create a share link for a single post"),
    ("batch", "Create a share link for a range of posts"),
    ("rbatch", "Create a share link with restrictions (reversed range)"),
    ("files", "Browse links you've generated"),
    ("broadcast", "Broadcast a message to every bot user"),
    ("cancel", "Cancel any ongoing batch task"),
    ("restart", "Hot-restart the bot (owner only)"),
    ("setcmd", "Push the command menu to Telegram (owner only)"),
]


def _start_reply_markup():
    return InlineKeyboardMarkup(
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


@Bot.on_callback_query(filters.regex("^(about|back|close|help|commands)$"))
async def cb_handler(client: Bot, query: CallbackQuery):
    data = query.data
    user = query.from_user or query.message.from_user

    if data == "about":
        bot_username = client.username or "NeonFilesBot"

        await query.message.edit_caption(
            caption=(
                f"🤖 <b>Bot Specifications</b>\n"
                f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                f"🏷 <b>Bot Name:</b>   <a href='https://t.me/{bot_username}'><b>{bot_username}</b></a>\n"
                f"📚 <b>Library:</b>    <code>Pyrogram {__version__}</code>\n"
                f"🐍 <b>Language:</b>   <code>Python 3</code>\n"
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

    elif data == "help":
        await query.message.edit_caption(
            caption=HELP_TEXT,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("🔒 Close", callback_data="close"),
                        InlineKeyboardButton("⬅️ Back", callback_data="back")
                    ]
                ]
            ),
        )

    elif data == "commands":
        lines = ["📜 <b>Available Commands</b>", "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄", "", "👤 <b>Everyone</b>"]
        for cmd, desc in USER_COMMANDS:
            lines.append(f"<code>/{cmd}</code> — {desc}")

        if user.id in ADMINS:
            lines.append("")
            lines.append("🛠 <b>Admin</b>")
            for cmd, desc in ADMIN_COMMANDS:
                lines.append(f"<code>/{cmd}</code> — {desc}")

        await query.message.edit_caption(
            caption="\n".join(lines),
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
        await query.message.edit_caption(
            caption=START_MSG.format(
                first=user.first_name,
                last=user.last_name,
                username=None if not user.username else '@' + user.username,
                mention=user.mention,
                id=user.id
            ),
            reply_markup=_start_reply_markup()
        )

    elif data == "close":
        await query.message.delete()
        try:
            await query.message.reply_to_message.delete()
        except:
            pass
