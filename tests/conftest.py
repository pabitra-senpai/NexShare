"""Safe dummy values so importing config during tests never hits real secrets."""

import os

_DEFAULTS = {
    "BOT_TOKEN": "123456:TEST_TOKEN",
    "API_ID": "12345",
    "API_HASH": "test_api_hash",
    "OWNER_ID": "1",
    "DB_URL": "mongodb://localhost:27017",
    "DB_NAME": "nexshare_test",
    "LOG_CHANNEL": "-1001234567890",
    "CHANNEL_ID": "-1001234567891",
    "FORCE_SUB_CHANNEL": "0",
}

for key, value in _DEFAULTS.items():
    os.environ.setdefault(key, value)
