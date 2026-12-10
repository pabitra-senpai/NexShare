import importlib

import pytest

import config


def test_optional_force_sub_is_disabled_by_default():
    assert config.FORCE_SUB_CHANNEL == 0


def test_bool_parsing(monkeypatch):
    try:
        monkeypatch.setenv("PROTECT_CONTENT", "yes")
        importlib.reload(config)
        assert config.PROTECT_CONTENT is True

        monkeypatch.setenv("PROTECT_CONTENT", "off")
        importlib.reload(config)
        assert config.PROTECT_CONTENT is False
    finally:
        monkeypatch.delenv("PROTECT_CONTENT", raising=False)
        importlib.reload(config)


def test_db_url_is_built_and_encoded_from_credentials(monkeypatch):
    try:
        monkeypatch.setenv("DB_USER", "user@name")
        monkeypatch.setenv("DB_PASSWORD", "p@ss!*")
        monkeypatch.setenv("DB_HOST", "cluster.mongodb.net")
        monkeypatch.delenv("DB_URL", raising=False)
        importlib.reload(config)
        assert config.DB_URL == (
            "mongodb+srv://user%40name:p%40ss%21%2A@cluster.mongodb.net/"
            "?retryWrites=true&w=majority"
        )
    finally:
        for key in ("DB_USER", "DB_PASSWORD", "DB_HOST"):
            monkeypatch.delenv(key, raising=False)
        monkeypatch.setenv("DB_URL", "mongodb://localhost:27017")
        importlib.reload(config)


def test_missing_required_value_fails_fast(monkeypatch):
    try:
        monkeypatch.setenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
        with pytest.raises(RuntimeError, match="BOT_TOKEN"):
            importlib.reload(config)
    finally:
        monkeypatch.setenv("BOT_TOKEN", "123456:TEST_TOKEN")
        importlib.reload(config)
