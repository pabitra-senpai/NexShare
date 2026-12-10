import asyncio
import time

import pymongo
from bson.objectid import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

from config import DB_URL, DB_NAME, LOGGER

logger = LOGGER(__name__)

dbclient = pymongo.MongoClient(DB_URL, serverSelectionTimeoutMS=10000)
database = dbclient[DB_NAME]
user_data = database["users"]
files_data = database["files"]
settings_data = database["settings"]


async def _run(function, *args, **kwargs):
    """Run a synchronous PyMongo call off the event loop.

    PyMongo is blocking; calling it directly from an async handler stalls the
    whole bot for the duration of every network round-trip.
    """
    return await asyncio.to_thread(function, *args, **kwargs)


async def ensure_indexes() -> None:
    """Create the index used by /files. Safe to call on every startup."""
    try:
        await _run(
            files_data.create_index,
            [("added_by", pymongo.ASCENDING), ("_id", pymongo.DESCENDING)],
            name="added_by_id",
        )
    except Exception as exc:
        # Index creation is an optimisation — never block startup for it.
        logger.warning("Could not create files index: %s", exc)


async def is_healthy() -> bool:
    try:
        await _run(dbclient.admin.command, "ping")
        return True
    except Exception as exc:
        logger.warning("MongoDB health check failed: %s", exc)
        return False


async def present_user(user_id: int) -> bool:
    found = await _run(user_data.find_one, {"_id": user_id})
    return bool(found)


async def add_user(user_id: int) -> None:
    # Upsert avoids a race when two /start messages arrive simultaneously.
    await _run(
        user_data.update_one,
        {"_id": user_id},
        {"$setOnInsert": {"joined_at": time.time()}},
        upsert=True,
    )


async def full_userbase():
    return await _run(lambda: [doc["_id"] for doc in user_data.find({}, {"_id": 1})])


async def get_user_ids(skip: int, limit: int):
    """Page through user IDs without loading the whole collection at once."""
    docs = await _run(
        lambda: list(user_data.find({}, {"_id": 1}).skip(skip).limit(limit)),
    )
    return [doc["_id"] for doc in docs]


async def count_users() -> int:
    return await _run(user_data.count_documents, {})


async def del_user(user_id: int) -> None:
    await _run(user_data.delete_one, {"_id": user_id})


async def get_setting(key: str):
    doc = await _run(settings_data.find_one, {"_id": key})
    return doc["value"] if doc else None


async def set_setting(key: str, value) -> None:
    await _run(
        settings_data.update_one,
        {"_id": key},
        {"$set": {"value": value}},
        upsert=True,
    )


# ------------------------------------------------------------------
# Generated-link index (backs /files)
#
# Link validity never depends on this collection — a link works as long as
# the message still exists in the DB channel. This is a per-admin lookup
# table so a generated link isn't lost when the chat scrolls past it.
# ------------------------------------------------------------------

async def add_file(added_by: int, msg_id: int, file_name: str, file_size: int,
                   link: str, kind: str = "single", end_msg_id: int = None):
    query = {
        "added_by": added_by,
        "msg_id": msg_id,
        "end_msg_id": end_msg_id,
        "kind": kind,
    }
    document = {
        "added_by": added_by,
        "msg_id": msg_id,
        "end_msg_id": end_msg_id,
        "file_name": file_name,
        "file_size": file_size,
        "link": link,
        "kind": kind,  # "single" | "batch" | "rbatch"
        "date": time.time(),
    }
    result = await _run(
        files_data.find_one_and_update,
        query,
        {"$setOnInsert": document},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return result["_id"] if result else None


async def get_user_files(added_by: int, skip: int, limit: int):
    def fetch():
        cursor = (
            files_data.find({"added_by": added_by})
            .sort("_id", pymongo.DESCENDING)
            .skip(skip)
            .limit(limit)
        )
        return list(cursor), files_data.count_documents({"added_by": added_by})

    return await _run(fetch)


async def get_file_record(file_db_id):
    try:
        object_id = ObjectId(file_db_id)
    except InvalidId:
        return None
    return await _run(files_data.find_one, {"_id": object_id})


async def delete_file_record(file_db_id):
    try:
        object_id = ObjectId(file_db_id)
    except InvalidId:
        return
    await _run(files_data.delete_one, {"_id": object_id})
