import os
import logging
from dotenv import load_dotenv
load_dotenv()

# --- Bot Credentials --- #
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN")
API_ID = int(os.environ.get("API_ID", "YOUR_API_ID"))
API_HASH = os.environ.get("API_HASH", "YOUR_API_HASH")

OWNER_ID = int(os.environ.get("OWNER_ID", "YOUR_TELEGRAM_ID"))
DB_URL = os.environ.get("DB_URL", "YOUR_MONGODB_URL")
DB_NAME = os.environ.get("DB_NAME", "file_sharebot")

LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "-100xxxxxxxxxx"))
CHANNEL_ID = int(os.environ.get("CHANNEL_ID", "-100xxxxxxxxxx"))
FORCE_SUB_CHANNEL = int(os.environ.get("FORCE_SUB_CHANNEL", "-100xxxxxxxxxx"))

FILE_AUTO_DELETE = int(os.environ.get("FILE_AUTO_DELETE", "300"))  # auto delete in seconds
PORT = int(os.environ.get("PORT", "8080"))
TG_BOT_WORKERS = int(os.environ.get("TG_BOT_WORKERS", "4"))

# --- Admins --- #
ADMINS = [OWNER_ID]
try:
    for x in os.environ.get("ADMINS", "").split():
        ADMINS.append(int(x))
except ValueError:
    raise Exception("Your Admins list does not contain valid integers.")

# --- Bot Messages --- #
CUSTOM_CAPTION = os.environ.get(
    "CUSTOM_CAPTION",
    "<b><i>Powered by: @AnidubflixHouse</i></b>"
)

PROTECT_CONTENT = os.environ.get("PROTECT_CONTENT", "False") == "True"
DISABLE_CHANNEL_BUTTON = os.environ.get("DISABLE_CHANNEL_BUTTON", "True") == "True"

BOT_UPTIME_TEXT = "<b><i>Bot Uptime</i> :</b>\n{uptime}"
USER_REPLY_TEXT = "⛔ <b>Access Denied</b>\n┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\nYou are not authorized to use this bot."

START_IMAGE = os.environ.get("START_IMAGE", "https://files.catbox.moe/uji1w4.png")

START_MSG = os.environ.get(
    "START_MESSAGE",
    "✦ <b>Welcome to Nex Share</b>\n"
    "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
    "Hello {mention}! I am a high-speed file storage and link generator bot.\n\n"
    "📥 <b>How to Use:</b>\n"
    "• Send or forward any file to get a secure share link.\n"
    "• Anyone with that link can retrieve the file safely.\n\n"
    "<i>⚡ Powered by @AnidubflixHouse</i>"
)

FORCE_MSG = os.environ.get(
    "FORCE_SUB_MESSAGE",
    "⛔ <b>Access Denied</b>\n"
    "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
    "You must join our official channel to download files from this bot.\n\n"
    "1. Click the <b>📢 Join Channel</b> button below.\n"
    "2. After joining, click on <b>🔄 Try Again</b>."
)

# --- Logging (Console only) --- #
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[logging.StreamHandler()]
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name)


# --- Keep-Alive URL --- #
KEEP_ALIVE_URL = os.environ.get("KEEP_ALIVE_URL", "")
