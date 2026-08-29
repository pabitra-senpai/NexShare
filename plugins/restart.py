import os
import sys
import asyncio
from pyrogram import filters
from bot import Bot
from config import OWNER_ID

MYSELFNEON = [OWNER_ID]
TEMP_FOLDERS = ["downloads", "temp"]

ongoing_tasks = []

def track_task(task: asyncio.Task):
    ongoing_tasks.append(task)
    task.add_done_callback(lambda t: ongoing_tasks.remove(t))

# Function to perform restart in the background (to avoid deadlock)
async def perform_restart(client):
    await asyncio.sleep(1.5)  # Give some time for the handler to finish execution
    try:
        await client.stop()
    except Exception as e:
        print(f"Error stopping client: {e}")
    
    # Restart the script
    os.execl(sys.executable, sys.executable, *sys.argv)

@Bot.on_message(filters.command("restart") & filters.user(MYSELFNEON))
async def restart_bot(client, message):
    # Send initial start message
    msg = await message.reply_text("♻️ <b>Restart Initiated</b>\n\n◌ Starting process…", quote=True)

    steps = [
        "⏳ Cancelling all ongoing tasks…",
        "🗑 Clearing temporary folders…",
        "🔄 Stopping bot and triggering server restart…"
    ]

    # Step 1: Cancel all ongoing tasks
    await asyncio.sleep(0.5)
    await msg.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[0]}")
    for task in ongoing_tasks[:]:
        if task != asyncio.current_task():  # Do not cancel our own restart task
            task.cancel()
    ongoing_tasks.clear()
    await asyncio.sleep(1)

    # Step 2: Clear temporary folders
    await msg.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[1]}")
    for folder in TEMP_FOLDERS:
        if os.path.exists(folder):
            for file in os.listdir(folder):
                try:
                    os.remove(os.path.join(folder, file))
                except Exception:
                    pass
    await asyncio.sleep(1)

    # Step 3: Trigger restart message
    await msg.edit_text(f"♻️ <b>Restart Initiated</b>\n\n{steps[2]}")
    await asyncio.sleep(1)

    try:
        await msg.delete()
    except:
        pass

    # Run restart as a background task to prevent deadlock
    asyncio.create_task(perform_restart(client))
