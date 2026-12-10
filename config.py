import os
import logging
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()


# Values that look configured but are not. They are treated as "unset" so a
# deployment fails fast with a readable message instead of a cryptic
# ValueError from int() or a Telegram auth error ten seconds later.
PLACEHOLDERS = {
    "",
    "YOUR_BOT_TOKEN",
    "YOUR_BOT_TOKEN_HERE",
    "YOUR_API_ID",
    "YOUR_API_HASH",
    "YOUR_TELEGRAM_ID",
    "YOUR_MONGODB_URL",
    "-100xxxxxxxxxx",
    "your_api_hash_here",
}


def _raw(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _required(name: str) -> str:
    value = _raw(name)
    if value in PLACEHOLDERS:
        raise RuntimeError(
            f"Missing or placeholder value for required environment variable {name}. "
            "Copy .env.example to .env and fill in real values."
        )
    return value


def _int(name: str, default=None, required: bool = False):
    value = _raw(name)
    if value in PLACEHOLDERS:
        if required:
            raise RuntimeError(
                f"Missing or placeholder value for required environment variable {name}."
            )
        return default
    try:
        return int(value)
    except ValueError:
        if required:
            raise RuntimeError(f"{name} must be an integer, got {value!r}.")
        return default


def _bool(name: str, default: bool) -> bool:
    value = _raw(name).lower()
    if not value:
        return default
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise RuntimeError(f"{name} must be True/False, got {value!r}.")


# --- Bot credentials (required) --- #
BOT_TOKEN = _required("BOT_TOKEN")
API_ID = _int("API_ID", required=True)
API_HASH = _required("API_HASH")
OWNER_ID = _int("OWNER_ID", required=True)

# --- Database (required) --- #
# Preferred: supply credentials separately and let us RFC-3986 encode them.
# This avoids the common "InvalidURI: Username and password must be escaped"
# error when a password contains @, !, *, #, / or similar characters.
DB_USER = _raw("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "").strip()
DB_HOST = _raw("DB_HOST")

if DB_USER and DB_PASSWORD and DB_HOST:
    DB_URL = (
        f"mongodb+srv://{quote_plus(DB_USER)}:{quote_plus(DB_PASSWORD)}"
        f"@{DB_HOST}/?retryWrites=true&w=majority"
    )
else:
    # Legacy fallback: a fully formed, already-encoded connection string.
    DB_URL = _required("DB_URL")

DB_NAME = _raw("DB_NAME", "file_sharebot") or "file_sharebot"

# --- Channels (required unless noted) --- #
LOG_CHANNEL = _int("LOG_CHANNEL", required=True)
CHANNEL_ID = _int("CHANNEL_ID", required=True)
# 0 (or an empty/placeholder value) disables force-subscribe entirely.
FORCE_SUB_CHANNEL = _int("FORCE_SUB_CHANNEL", default=0) or 0

FILE_AUTO_DELETE = _int("FILE_AUTO_DELETE", default=300) or 300
PORT = _int("PORT", default=8080) or 8080
TG_BOT_WORKERS = _int("TG_BOT_WORKERS", default=4) or 4
MAX_BATCH_SIZE = _int("MAX_BATCH_SIZE", default=1000) or 1000

# --- Admins --- #
ADMINS = [OWNER_ID]
for raw_admin in _raw("ADMINS").split():
    try:
        admin_id = int(raw_admin)
    except ValueError:
        raise RuntimeError(f"ADMINS must contain only numeric IDs, got {raw_admin!r}.")
    if admin_id not in ADMINS:
        ADMINS.append(admin_id)

# --- Branding (all overridable via .env) --- #
POWERED_BY = _raw("POWERED_BY", "@pabitra_senpai") or "@pabitra_senpai"
UPDATES_CHANNEL = _raw("UPDATES_CHANNEL", "Nex_Botz") or "Nex_Botz"
# /roadmap publishes here; defaults to the updates channel. Accepts a
# username (@Nex_Botz or Nex_Botz) or a numeric channel ID.
ROADMAP_CHANNEL = _raw("ROADMAP_CHANNEL", UPDATES_CHANNEL) or UPDATES_CHANNEL
DEVELOPER_NAME = _raw("DEVELOPER_NAME", "@pabitra_senpai") or "@pabitra_senpai"
DEVELOPER_URL = _raw("DEVELOPER_URL", "https://t.me/pabitra_senpai") or "https://t.me/pabitra_senpai"
HOSTING_PROVIDER = _raw("HOSTING_PROVIDER", "Self-hosted") or "Self-hosted"
DELIVERY_STICKER = _raw("DELIVERY_STICKER", "")

PROTECT_CONTENT = _bool("PROTECT_CONTENT", False)
DISABLE_CHANNEL_BUTTON = _bool("DISABLE_CHANNEL_BUTTON", True)

BOT_UPTIME_TEXT = "⏱ <b>Bot Uptime</b>\n\n<code>{uptime}</code>"
USER_REPLY_TEXT = (
    "⚠ <b>Not Authorized</b>\n\n"
    "You don't have permission to use this bot directly.\n\n"
    "<blockquote>If you believe this is a mistake, contact the administrator.</blockquote>"
)

START_IMAGE = _raw("START_IMAGE", "https://files.catbox.moe/uji1w4.png") or "https://files.catbox.moe/uji1w4.png"

START_MSG = os.environ.get(
    "START_MESSAGE",
    "✦ <b>Welcome to Nex Share</b>\n\n"
    "Hello {mention}! I'm a fast, self-hosted file storage and link generator bot.\n\n"
    "📥 <b>How to use</b>\n"
    "• Send or forward any file to get a secure share link.\n"
    "• Anyone with that link can retrieve the file safely.\n\n"
    f"<blockquote>⚡ Powered by {POWERED_BY}</blockquote>"
)

FORCE_MSG = os.environ.get(
    "FORCE_SUB_MESSAGE",
    "⛔ <b>Access Restricted</b>\n\n"
    "You must join our channel before downloading files from this bot.\n\n"
    "<blockquote>1. Tap <b>📢 Join Channel</b> below.\n2. Then tap <b>🔄 Try Again</b>.</blockquote>"
)

CUSTOM_CAPTION = os.environ.get("CUSTOM_CAPTION", f"<b><i>Powered by: {POWERED_BY}</i></b>")

# --- Logging (console only) --- #
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[logging.StreamHandler()],
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name)


# --- Keep-alive --- #
KEEP_ALIVE_URL = _raw("KEEP_ALIVE_URL")
