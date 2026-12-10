"""Central registry for cancellable background tasks.

Keeping this in one module lets /restart cancel every interactive task and
lets /cancel target a single user without plugins reaching into each other.
"""

import asyncio

from config import LOGGER

logger = LOGGER(__name__)

# user_id -> asyncio.Task
ACTIVE_TASKS: dict[int, asyncio.Task] = {}

# Tasks that outlive a single user session (delivery auto-delete, keep-alive).
BACKGROUND_TASKS: set[asyncio.Task] = set()


def register(user_id: int, task: asyncio.Task) -> None:
    ACTIVE_TASKS[user_id] = task


def forget(user_id: int, task: asyncio.Task | None = None) -> None:
    if ACTIVE_TASKS.get(user_id) is task or task is None:
        ACTIVE_TASKS.pop(user_id, None)


def cancel_user(user_id: int) -> bool:
    task = ACTIVE_TASKS.pop(user_id, None)
    if task and not task.done():
        task.cancel()
        return True
    return False


def cancel_all() -> int:
    tasks = [task for task in ACTIVE_TASKS.values() if not task.done()]
    ACTIVE_TASKS.clear()
    for task in tasks:
        task.cancel()
    for task in list(BACKGROUND_TASKS):
        if not task.done():
            task.cancel()
    return len(tasks)


def track_background(task: asyncio.Task) -> asyncio.Task:
    """Keep a strong reference so asyncio's GC cannot collect a live task."""
    BACKGROUND_TASKS.add(task)
    task.add_done_callback(BACKGROUND_TASKS.discard)
    return task
