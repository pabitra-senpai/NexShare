import base64
import html
import re
import asyncio
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus
from config import FORCE_SUB_CHANNEL, ADMINS
from pyrogram.errors.exceptions.bad_request_400 import UserNotParticipant
from pyrogram.errors import FloodWait


def esc(text) -> str:
    """
    HTML-escape dynamic content before it's placed inside an HTML-parsed
    Telegram message (file names, user names, exception text, etc.), so
    stray <, >, or & characters can't break formatting or produce a
    Telegram parse error.
    """
    if text is None:
        return ""
    return html.escape(str(text))

async def is_subscribed(filter, client, update):
    if not FORCE_SUB_CHANNEL:
        return True
    user_id = update.from_user.id
    if user_id in ADMINS:
        return True
    try:
        member = await client.get_chat_member(chat_id=FORCE_SUB_CHANNEL, user_id=user_id)
    except UserNotParticipant:
        return False

    if not member.status in [ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.MEMBER]:
        return False
    else:
        return True

async def encode(string):
    string_bytes = string.encode("ascii")
    base64_bytes = base64.urlsafe_b64encode(string_bytes)
    base64_string = (base64_bytes.decode("ascii")).strip("=")
    return base64_string

async def decode(base64_string):
    base64_string = base64_string.strip("=")
    base64_bytes = (base64_string + "=" * (-len(base64_string) % 4)).encode("ascii")
    string_bytes = base64.urlsafe_b64decode(base64_bytes)
    string = string_bytes.decode("ascii")
    return string

async def get_messages(client, message_ids):
    messages = []
    total_messages = 0
    while total_messages != len(message_ids):
        temb_ids = message_ids[total_messages:total_messages+200]
        try:
            msgs = await client.get_messages(
                chat_id=client.db_channel.id,
                message_ids=temb_ids
            )
        except FloodWait as e:
            await asyncio.sleep(e.value)
            try:
                msgs = await client.get_messages(
                    chat_id=client.db_channel.id,
                    message_ids=temb_ids
                )
            except Exception:
                msgs = []
        except Exception:
            msgs = []
        total_messages += len(temb_ids)
        if msgs:
            messages.extend(msgs)
    return messages

async def get_message_id(client, message):
    if message.forward_from_chat:
        if message.forward_from_chat.id == client.db_channel.id:
            return message.forward_from_message_id
        else:
            return 0
    elif message.forward_sender_name:
        return 0
    elif message.text:
        pattern = r"https://t.me/(?:c/)?(.*)\/(\d+)"
        matches = re.match(pattern, message.text)
        if not matches:
            return 0
        channel_id = matches.group(1)
        msg_id = int(matches.group(2))
        if channel_id.isdigit():
            if f"-100{channel_id}" == str(client.db_channel.id):
                return msg_id
        else:
            if channel_id == client.db_channel.username:
                return msg_id
    else:
        return 0

def get_file_details(message):
    """
    Pulls a display name, size, and mime type out of whatever kind of
    media a message carries (document/video/audio/voice/video_note/
    photo/animation/sticker). Falls back to a generic label for media
    types (photo, sticker, voice...) that don't carry a file_name.
    Returns (file_name, file_size, mime_type) — file_name is never
    None, so callers can always display something.
    """
    media = (
        message.document or message.video or message.audio or message.voice or
        message.video_note or message.animation or message.sticker or
        (message.photo if message.photo else None)
    )
    if not media:
        return "File", 0, ""

    file_name = getattr(media, "file_name", None)
    if not file_name:
        if message.video:
            file_name = "Video"
        elif message.audio:
            file_name = "Audio"
        elif message.voice:
            file_name = "Voice Message"
        elif message.video_note:
            file_name = "Video Note"
        elif message.photo:
            file_name = "Photo"
        elif message.animation:
            file_name = "GIF"
        elif message.sticker:
            file_name = "Sticker"
        else:
            file_name = "File"

    file_size = getattr(media, "file_size", 0) or 0
    mime_type = getattr(media, "mime_type", "") or ""
    return file_name, file_size, mime_type


def humanbytes(size):
    if not size:
        return ""
    power = 2 ** 10
    n = 0
    units = {0: "", 1: "K", 2: "M", 3: "G", 4: "T"}
    size = float(size)
    while size > power and n < 4:
        size /= power
        n += 1
    return f"{round(size, 2)} {units[n]}B"


def get_readable_time(seconds: int) -> str:
    count = 0
    up_time = ""
    time_list = []
    time_suffix_list = ["s", "m", "h", "days"]
    while count < 4:
        count += 1
        remainder, result = divmod(seconds, 60) if count < 3 else divmod(seconds, 24)
        if seconds == 0 and remainder == 0:
            break
        time_list.append(int(result))
        seconds = int(remainder)
    hmm = len(time_list)
    for x in range(hmm):
        time_list[x] = str(time_list[x]) + time_suffix_list[x]
    if len(time_list) == 4:
        up_time += f"{time_list.pop()}, "
    time_list.reverse()
    up_time += ":".join(time_list)
    return up_time

subscribed = filters.create(is_subscribed)
