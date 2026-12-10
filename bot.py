import asyncio
import sys
from datetime import datetime, timedelta, timezone

import aiohttp
from aiohttp import web
from pyrogram import Client
from pyrogram.enums import ParseMode

from config import (
    API_HASH, API_ID, BOT_TOKEN, TG_BOT_WORKERS, FORCE_SUB_CHANNEL,
    CHANNEL_ID, PORT, LOG_CHANNEL, KEEP_ALIVE_URL, LOGGER,
)
from database.database import ensure_indexes
from helper_func import esc
from plugins import web_server

logger = LOGGER(__name__)

# Pyrofork's original lower bound rejects some large channel IDs.
import pyrogram.utils  # noqa: E402

pyrogram.utils.MIN_CHANNEL_ID = -1009999999999

IST = timezone(timedelta(hours=5, minutes=30))


async def keep_alive() -> None:
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        while True:
            try:
                async with session.get(KEEP_ALIVE_URL) as response:
                    logger.info("Keep-alive ping: HTTP %s", response.status)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Keep-alive request failed: %s", exc)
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
        )
        self._web_runner = None
        self._keep_alive_task = None

    async def start(self):
        await super().start()
        usr_bot_me = await self.get_me()
        self.uptime = datetime.now(timezone.utc)
        self.username = usr_bot_me.username
        bot_mention = f"@{usr_bot_me.username}"

        if FORCE_SUB_CHANNEL:
            try:
                link = (await self.get_chat(FORCE_SUB_CHANNEL)).invite_link
                if not link:
                    await self.export_chat_invite_link(FORCE_SUB_CHANNEL)
                    link = (await self.get_chat(FORCE_SUB_CHANNEL)).invite_link
                self.invitelink = link
            except Exception as exc:
                logger.critical("Cannot resolve FORCE_SUB_CHANNEL invite link: %s", exc)
                await self.send_message(
                    LOG_CHANNEL,
                    "✗ <b>Force Sub Link Error</b>\n\n"
                    "Failed to fetch the invite link for <code>FORCE_SUB_CHANNEL</code>.\n\n"
                    f"<blockquote>⚠ <b>Error:</b> <code>{esc(exc)}</code></blockquote>",
                )
                raise SystemExit(1)

        try:
            self.db_channel = await self.get_chat(CHANNEL_ID)
        except Exception as exc:
            logger.critical("Cannot connect to CHANNEL_ID %s: %s", CHANNEL_ID, exc)
            await self.send_message(
                LOG_CHANNEL,
                "✗ <b>DB Channel Connection Error</b>\n\n"
                "Failed to connect to the DB channel.\n\n"
                f"⚠ <b>Error:</b> <code>{esc(exc)}</code>\n"
                f"📌 <b>Check CHANNEL_ID:</b> <code>{esc(CHANNEL_ID)}</code>",
            )
            raise SystemExit(1)

        now = datetime.now(IST)
        restart_text = (
            "🤖 <b>Bot Deployed / Restarted ♻️</b>\n\n"
            f"🏷 <b>Bot:</b> {bot_mention}\n"
            f"📅 <b>Date:</b> <code>{now.strftime('%d-%b-%Y')}</code>\n"
            f"⏰ <b>Time:</b> <code>{now.strftime('%I:%M %p')}</code>"
        )
        await self.send_message(LOG_CHANNEL, restart_text)

        self.set_parse_mode(ParseMode.HTML)
        await ensure_indexes()

        self._web_runner = web.AppRunner(await web_server())
        await self._web_runner.setup()
        await web.TCPSite(self._web_runner, "0.0.0.0", PORT).start()

        if KEEP_ALIVE_URL:
            self._keep_alive_task = asyncio.create_task(keep_alive())

    async def stop(self, *args):
        if self._keep_alive_task and not self._keep_alive_task.done():
            self._keep_alive_task.cancel()
        if self._web_runner:
            await self._web_runner.cleanup()
        try:
            if self.is_connected:
                await self.send_message(LOG_CHANNEL, "✗ <b>Bot Stopped</b>")
        except Exception as exc:
            logger.error("Could not send stop message: %s", exc)
        finally:
            await super().stop(*args)
