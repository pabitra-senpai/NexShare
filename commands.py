"""Discover every command the bot actually handles and build BotCommand objects."""

from pyrogram.types import BotCommand

COMMAND_DESCRIPTIONS = {
    "start": "⚡ Start / open a shared link",
    "users": "📊 Database statistics",
    "uptime": "⏱️ Uptime and database ping",
    "id": "🆔 Get your Telegram ID",
    "genlink": "🔗 Single share link (admin)",
    "batch": "📦 Batch link (admin)",
    "rbatch": "🔐 Protected batch link (admin)",
    "files": "🗂 Your generated links (admin)",
    "file": "🗂 Your generated links (admin)",
    "broadcast": "📢 Broadcast to all users (admin)",
    "cancel": "🛑 Cancel current task (admin)",
    "restart": "♻️ Hot restart (owner)",
    "setcmd": "⌨️ Publish public command menu (owner)",
    "allcmd": "⌨️ Publish every command (owner)",
}


def extract_commands_from_filter(flt, out: set | None = None) -> set:
    """Recursively find `filters.command(...)` objects in a filter tree."""
    if out is None:
        out = set()
    if flt is None:
        return out

    commands = getattr(flt, "commands", None)
    if commands:
        out.update(commands)

    for attribute in ("base", "other", "filters"):
        child = getattr(flt, attribute, None)
        if child is not None and child is not flt:
            extract_commands_from_filter(child, out)

    if isinstance(flt, (list, tuple, set)):
        for child in flt:
            extract_commands_from_filter(child, out)

    return out


def collect_commands(client) -> list[str]:
    """Read commands from the live handler registry of a running client."""
    found: set[str] = set()
    dispatcher = getattr(client, "dispatcher", None)
    groups = getattr(dispatcher, "groups", {}) or {}
    for handlers in groups.values():
        for handler in handlers:
            extract_commands_from_filter(getattr(handler, "filters", None), found)
    return sorted(found)


def build_bot_commands(names) -> list[BotCommand]:
    return [BotCommand(name, COMMAND_DESCRIPTIONS.get(name, "Command")) for name in names]
