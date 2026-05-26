import os
import logging

# --- Bot Credentials --- #
BOT_TOKEN = os.environ.get("BOT_TOKEN", "[REDACTED]")
API_ID = int(os.environ.get("API_ID", "29500970"))
API_HASH = os.environ.get("API_HASH", "577fc6b83aa8f8b7aa8f2bda70ae368e")

OWNER_ID = int(os.environ.get("OWNER_ID", "8138022365"))
DB_URL = os.environ.get("DB_URL", "mongodb+srv://pabitrasenpai_db_user:jRMrsb8LIgMFuNqP@cluster0.lzwcm1o.mongodb.net/?appName=Cluster0")
DB_NAME = os.environ.get("DB_NAME", "file_sharebot")

LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "-1003941654229"))
CHANNEL_ID = int(os.environ.get("CHANNEL_ID", "-1003649480993"))
FORCE_SUB_CHANNEL = int(os.environ.get("FORCE_SUB_CHANNEL", "-1002774729143"))

FILE_AUTO_DELETE = int(os.environ.get("FILE_AUTO_DELETE", "300"))  # auto delete in seconds
PORT = int(os.environ.get("PORT", "8080"))
TG_BOT_WORKERS = int(os.environ.get("TG_BOT_WORKERS", "4"))

# --- Admins --- #
ADMINS = [8138022365]
try:
    for x in os.environ.get("ADMINS", "5567850476").split():
        ADMINS.append(int(x))
except ValueError:
    raise Exception("Your Admins list does not contain valid integers.")
ADMINS.append(OWNER_ID)

# --- Bot Messages --- #
CUSTOM_CAPTION = os.environ.get(
    "CUSTOM_CAPTION",
    "<b><i>Pᴏᴡᴇʀᴅ ʙʏ:@AnidubflixHouse</i></b>"
)

PROTECT_CONTENT = os.environ.get("PROTECT_CONTENT", "False") == "True"
DISABLE_CHANNEL_BUTTON = os.environ.get("DISABLE_CHANNEL_BUTTON", "True") == "True"

BOT_UPTIME_TEXT = "<b><i>Bᴏᴛ Uᴘᴛɪᴍᴇ</i> :</b>\n{uptime}"
USER_REPLY_TEXT = "<b><i>Yᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀᴜᴛʜᴏʀɪᴢᴇᴅ ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.</i></b>"

START_IMAGE = os.environ.get("START_IMAGE", "https://files.catbox.moe/uji1w4.png")

START_MSG = os.environ.get(
    "START_MESSAGE",
    "<b><i>👋 Hᴇʟʟᴏ !! {mention}\n\nI ᴀᴍ Tᴏʙɪʀᴀᴍᴀ, ᴀ ʙᴏᴛ ᴛʜᴀᴛ ʜᴇʟᴘs ʏᴏᴜ Sᴀᴠᴇ Pʀɪᴠᴀᴛᴇ Fɪʟᴇs ɪɴ ᴀ Sᴘᴇᴄɪғɪᴇᴅ Cʜᴀɴɴᴇʟ.\nUꜱᴇʀꜱ Cᴀɴ Aᴄᴄᴇꜱꜱ ᴛʜᴇᴍ ᴠɪᴀ Sᴘᴇᴄɪᴀʟ Lɪɴᴋꜱ 🔐\n\n➥ Sᴇɴᴅ ᴀɴʏ Fɪʟᴇ ᴛᴏ ɢᴇᴛ ʏᴏᴜʀ Sᴘᴇᴄɪᴀʟ Lɪɴᴋ 🖇️</i></b>"
)

FORCE_MSG = os.environ.get(
    "FORCE_SUB_MESSAGE",
    "<b><u>⛓ Aᴄᴄᴇss Lɪᴍɪᴛᴇᴅ</u></b>\n\n"
    "<i>Tᴏʙɪʀᴀᴍᴀ ʜᴇʀᴇ! Yᴏᴜ ɴᴇᴇᴅ ᴛᴏ ᴊᴏɪɴ ᴏᴜʀ Mᴀɪɴ Cʜᴀɴɴᴇʟ ᴛᴏ Aᴄᴄᴇss Fɪʟᴇs ᴀɴᴅ Fᴇᴀᴛᴜʀᴇs 🔐\n\n"
    "🌿 Jᴏɪɴ ɴᴏᴡ ᴀɴᴅ ᴛʀʏ ᴀɢᴀɪɴ!</i>"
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
KEEP_ALIVE_URL = os.environ.get("KEEP_ALIVE_URL", "https://file-share-bot-v1-3jed.onrender.com")
