import time
import pymongo, os
from bson.objectid import ObjectId
from bson.errors import InvalidId
from config import DB_URL, DB_NAME

dbclient = pymongo.MongoClient(DB_URL)
database = dbclient[DB_NAME]
user_data = database['users']
files_data = database['files']


async def present_user(user_id: int):
    found = user_data.find_one({'_id': user_id})
    return bool(found)


async def add_user(user_id: int):
    user_data.insert_one({'_id': user_id})
    return


async def full_userbase():
    user_docs = user_data.find()
    user_ids = []
    for doc in user_docs:
        user_ids.append(doc['_id'])
    return user_ids


async def del_user(user_id: int):
    user_data.delete_one({'_id': user_id})
    return


# ------------------------------------------------------------------
# Generated-link index (backs the /files command)
#
# Nothing about link validity depends on this collection — links keep
# working purely based on the message still existing in the DB
# channel. This is just a per-admin lookup table so a generated link
# isn't lost the moment the chat scrolls past it.
# ------------------------------------------------------------------

async def add_file(added_by: int, msg_id: int, file_name: str, file_size: int,
                    link: str, kind: str = "single", end_msg_id: int = None):
    doc = {
        'added_by': added_by,
        'msg_id': msg_id,
        'end_msg_id': end_msg_id,
        'file_name': file_name,
        'file_size': file_size,
        'link': link,
        'kind': kind,  # "single" | "batch" | "rbatch"
        'date': time.time(),
    }
    result = files_data.insert_one(doc)
    return result.inserted_id


async def get_user_files(added_by: int, skip: int, limit: int):
    cursor = files_data.find({'added_by': added_by}).sort('_id', pymongo.DESCENDING).skip(skip).limit(limit)
    files = list(cursor)
    total = files_data.count_documents({'added_by': added_by})
    return files, total


async def get_file_record(file_db_id):
    try:
        return files_data.find_one({'_id': ObjectId(file_db_id)})
    except InvalidId:
        return None


async def delete_file_record(file_db_id):
    try:
        files_data.delete_one({'_id': ObjectId(file_db_id)})
    except InvalidId:
        pass
