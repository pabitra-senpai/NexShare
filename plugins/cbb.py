import platform

from pyrogram import __version__, filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from bot import Bot
from config import (
    ADMINS, DEVELOPER_NAME, DEVELOPER_URL, HOSTING_PROVIDER,
    LOGGER, OWNER_ID, START_MSG, UPDATES_CHANNEL,
)
from helper_func import esc

logger = LOGGER(__name__)

HELP_TEXT = (
    "🆘 <b>How To Use</b>\n\n"
    "• Tap a share link you were sent — the bot delivers the file straight to this chat.\n"
    "• Delivered files auto-delete after a while, so save or forward them quickly.\n"
    "• If a link says you need to join a channel first, tap <b>📢 Join Channel</b>, then hit the link again.\n\n"
    "<blockquote>Tap 📜 Commands below to see everything the bot can do.</blockquote>"
)

USER_COMMANDS = [
    ("start", "Start the bot / open a shared link"),
    ("users", "View bot statistics"),
    ("uptime", "Check uptime and database ping"),
    ("id", "Get your Telegram user/chat ID"),
]

ADMIN_COMMANDS = [
    ("genlink", "Create a link for a single post"),
    ("batch", "Create a link for a range of posts"),
    ("rbatch", "Create a protected link for a reversed range"),
    ("files", "Browse links you've generated"),
    ("broadcast", "Broadcast a message to every user"),
    ("cancel", "Cancel an ongoing task"),
]


def _start_reply_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("💖 Updates", url=f"https://t.me/{UPDATES_CHANNEL}"),
                InlineKeyboardButton("😎 About", callback_data="about"),
            ],
            [
                InlineKeyboardButton("🆘 Help", callback_data="help"),
                InlineKeyboardButton("📜 Commands", callback_data="commands"),
            ],
        ]
    )


async def _edit(query: CallbackQuery, text: str, markup: InlineKeyboardMarkup) -> None:
    """The start message is normally a photo, but fall back to plain text."""
    if query.message.photo:
        await query.message.edit_caption(caption=text, reply_markup=markup)
    else:
        await query.message.edit_text(
            text=text, reply_markup=markup, disable_web_page_preview=True
        )


def _nav_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🔒 Close", callback_data="close"),
        InlineKeyboardButton("⬅️ Back", callback_data="back"),
    ]])


@Bot.on_callback_query(filters.regex("^(about|back|close|help|commands)$"))
async def cb_handler(client: Bot, query: CallbackQuery):
    data = query.data
    user = query.from_user or query.message.from_user

    if data == "about":
        bot_username = client.username or "NexShareBot"
        text = (
            "🤖 <b>Bot Specifications</b>\n\n"
            f"🏷 <b>Bot:</b> <a href='https://t.me/{bot_username}'>@{bot_username}</a>\n"
            f"📚 <b>Library:</b> <code>Pyrofork {__version__}</code>\n"
            f"🐍 <b>Language:</b> <code>Python {platform.python_version()}</code>\n"
            f"🚀 <b>Hosting:</b> <code>{esc(HOSTING_PROVIDER)}</code>\n"
            f"📢 <b>Updates:</b> <a href='https://t.me/{UPDATES_CHANNEL}'>@{UPDATES_CHANNEL}</a>\n"
            f"🧑‍💻 <b>Developer:</b> <a href='{DEVELOPER_URL}'>{esc(DEVELOPER_NAME)}</a>"
        )
        await _edit(query, text, _nav_markup())

    elif data == "help":
        await _edit(query, HELP_TEXT, _nav_markup())

    elif data == "commands":
        lines = ["❖ <b>Available Commands</b>", "", "👤 <b>Everyone</b>"]
        for cmd, desc in USER_COMMANDS:
            lines.append(f"<code>/{cmd}</code> — {desc}")
        if user and user.id in ADMINS:
            lines += ["", "🛠 <b>Admin</b>"]
            for cmd, desc in ADMIN_COMMANDS:
                lines.append(f"<code>/{cmd}</code> — {desc}")
        if user and user.id == OWNER_ID:
            lines += ["", "👑 <b>Owner</b>"]
            for cmd, desc in [
                ("restart", "Hot-restart the bot"),
                ("setcmd", "Publish Telegram's command menu"),
                ("allcmd", "Publish every command at once"),
            ]:
                lines.append(f"<code>/{cmd}</code> — {desc}")
        await _edit(query, "\n".join(lines), _nav_markup())

    elif data == "back":
        await _edit(
            query,
            START_MSG.format(
                first=user.first_name if user else "",
                last=user.last_name if user else None,
                username=None if not user or not user.username else "@" + user.username,
                mention=user.mention if user else "",
                id=user.id if user else 0,
            ),
            _start_reply_markup(),
        )

    elif data == "close":
        try:
            await query.message.delete()
        except Exception as exc:
            logger.debug("Could not delete message: %s", exc)
        try:
            if query.message.reply_to_message:
                await query.message.reply_to_message.delete()
        except Exception:
            pass
