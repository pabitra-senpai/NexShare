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
            bot_token=BOT_TOKEN,
            in_memory=True  # ✅ FIX: session file disk এ save হবে না, restart এ নতুন login হবে না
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
                    f"❌ Failed to get invite link for FORCE_SUB_CHANNEL\n\nError: `{a}`"
                )
                sys.exit()

        # DB Channel Check
        try:
            db_channel = await self.get_chat(CHANNEL_ID)
            self.db_channel = db_channel
        except Exception as e:
            await self.send_message(
                LOG_CHANNEL,
                f"❌ Failed to connect DB channel.\nError: `{e}`\n\nCheck CHANNEL_ID: `{CHANNEL_ID}`"
            )
            sys.exit()

        # Bot Start Log
        now = datetime.now(IST)
        restart_text = (
            f"<b>🤖 <i>Bot Deployed / Restarted ♻️</b></i>\n"
            f"<i><b>- {bot_mention}</i></b>\n\n"
            f"<b><i>- Date :</b> {now.strftime('%d-%b-%Y')}</i>\n"
            f"<b><i>- Time :</b> {now.strftime('%I:%M %p')}</i>\n"
            f"<b><i>- @neonfiles</i></b>"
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
        # ✅ FIX: super().stop() আগে call করলে client disconnect হয়,
        # তারপর send_message করা যায় না — তাই order উল্টো করা হলো
        try:
            if self.is_connected:
                await self.send_message(LOG_CHANNEL, "❌ Bot Stopped!")
        except Exception as e:
            logging.error(f"Stop message failed: {e}")
        finally:
            await super().stop()
