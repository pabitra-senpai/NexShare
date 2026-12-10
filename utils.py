"""Pure helpers with no Telegram or database dependencies (easy to test)."""


def truncate(name: str, max_len: int = 28) -> str:
    name = name or "Unknown"
    if len(name) <= max_len:
        return name
    return name[: max_len - 3].rstrip() + "..."


def kind_label(kind: str) -> str:
    return {"single": "", "batch": "📦 ", "rbatch": "🔐 "}.get(kind, "")


def id_range(start: int, end: int):
    """Expand a (start, end) message-id pair, forwards or backwards."""
    if start == end:
        return [start]
    if start < end:
        return list(range(start, end + 1))
    return list(range(start, end - 1, -1))
