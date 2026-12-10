"""Parse ROADMAP.md and render it as a Telegram HTML message.

Kept free of Telegram/database imports so it can be unit tested directly.
"""

import html
import re

SECTION_ORDER = [
    "✅ Shipped",
    "🚧 In Progress",
    "📋 Planned",
    "💡 Ideas",
    "❌ Dropped",
]

_ITEM_RE = re.compile(r"- \*\*(.+?)\*\*\s*[—:-]\s*(.+)")


def parse_roadmap(text: str):
    """Return (last_updated, {section: [(id, description), ...]})."""
    last_updated = ""
    sections: dict[str, list[tuple[str, str]]] = {}
    current = None

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("last updated:"):
            last_updated = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("## "):
            current = stripped[3:].strip()
            sections.setdefault(current, [])
        elif stripped.startswith("- ") and current:
            match = _ITEM_RE.match(stripped)
            if match:
                sections[current].append(
                    (match.group(1).strip(), match.group(2).strip())
                )
    return last_updated, sections


def render_roadmap(text: str, title: str = "NexShare Roadmap") -> str:
    last_updated, sections = parse_roadmap(text)
    lines = [f"📌 <b>{html.escape(title)}</b>"]
    if last_updated:
        lines.append(f"🗓 <b>Updated:</b> <code>{html.escape(last_updated)}</code>")

    ordered = [s for s in SECTION_ORDER if s in sections]
    ordered += [s for s in sections if s not in SECTION_ORDER]

    for section in ordered:
        items = sections.get(section) or []
        lines += ["", f"<b>{html.escape(section)}</b>"]
        if items:
            for item_id, description in items:
                lines.append(
                    f"• <code>{html.escape(item_id)}</code> — {html.escape(description)}"
                )
        else:
            lines.append("<i>(empty)</i>")

    lines += [
        "",
        "<blockquote>Source: ROADMAP.md · Vote in the pinned poll for the next feature.</blockquote>",
    ]
    return "\n".join(lines)
