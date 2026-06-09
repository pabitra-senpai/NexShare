import os
import sys
import asyncio
import logging
import aiohttp
from aiohttp import web
from plugins import web_server
import pyromod.listen
from pyrogram import Client
from pyrogram.enums import ParseMode
from pyrogram.types import Message
from datetime import datetime, timedelta, timezone
from config import (
    API_HASH, API_ID, BOT_TOKEN, TG_BOT_WORKERS,
    FORCE_SUB_CHANNEL, CHANNEL_ID, PORT, LOG_CHANNEL, KEEP_ALIVE_URL
)
import pyrogram.utils
import pyrogram

pyrogram.utils.MIN_CHANNEL_ID = -1009999999999

IST = timezone(timedelta(hours=5, minutes=30))

async def keep_alive():
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                await session.get(KEEP_ALIVE_URL)
                logging.info("Sent keep-alive request.")
            except Exception as e:
                logging.error(f"Keep-alive request failed: {e}")
            await asyncio.sleep(300)

class Bot(Client):
    def __init__(self):
        super().__init__(
            name="Bot",
            api_hash=API_HASH,
            api_id=API_ID,
            plugins={"root": "plugins"},
            workers=TG_BOT_WORKERS,
            bot_token=BOT_TOKEN
            # Removed in_memory=True to prevent Repeated Login FloodWait errors
        )

    async def start(self):
        await super().start()
        usr_bot_me = await self.get_me()
        self.uptime = datetime.now()
        self.username = usr_bot_me.username
        bot_mention = f"@{usr_bot_me.username}"

        # Force Sub Check
        if FORCE_SUB_CHANNEL:
            try:
                link = (await self.get_chat(FORCE_SUB_CHANNEL)).invite_link
                if not link:
                    await self.export_chat_invite_link(FORCE_SUB_CHANNEL)
                    link = (await self.get_chat(FORCE_SUB_CHANNEL)).invite_link
                self.invitelink = link
            except Exception as a:
                await self.send_message(
                    LOG_CHANNEL,
                    f"❌ <b>Force Sub Link Error</b>\n"
                    f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                    f"Failed to fetch invite link for FORCE_SUB_CHANNEL.\n\n"
                    f"⚠️ <b>Error:</b> <code>{a}</code>"
                )
                sys.exit()

        # DB Channel Check
        try:
            db_channel = await self.get_chat(CHANNEL_ID)
            self.db_channel = db_channel
        except Exception as e:
            await self.send_message(
                LOG_CHANNEL,
                f"❌ <b>DB Channel Connection Error</b>\n"
                f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
                f"Failed to connect to the DB channel.\n\n"
                f"⚠️ <b>Error:</b> <code>{e}</code>\n"
                f"📌 <b>Check CHANNEL_ID:</b> <code>{CHANNEL_ID}</code>"
            )
            sys.exit()

        # Bot Start Log
        now = datetime.now(IST)
        restart_text = (
            f"🤖 <b>Bot Deployed / Restarted ♻️</b>\n"
            f"┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄\n"
            f"🏷 <b>Bot:</b>      {bot_mention}\n"
            f"📅 <b>Date:</b>     <code>{now.strftime('%d-%b-%Y')}</code>\n"
            f"⏰ <b>Time:</b>     <code>{now.strftime('%I:%M %p')}</code>\n\n"
            f"<i>⚡ @AnidubflixHouse</i>"
        )
        await self.send_message(LOG_CHANNEL, restart_text)

        self.set_parse_mode(ParseMode.HTML)

        # Web server
        app = web.AppRunner(await web_server())
        await app.setup()
        await web.TCPSite(app, "0.0.0.0", PORT).start()

        # Keep-alive
        if KEEP_ALIVE_URL:
            asyncio.create_task(keep_alive())

    async def stop(self, *args):
        try:
            if self.is_connected:
                await self.send_message(LOG_CHANNEL, "❌ <b>Bot Stopped!</b>")
        except Exception as e:
            logging.error(f"Stop message failed: {e}")
        finally:
            await super().stop()
