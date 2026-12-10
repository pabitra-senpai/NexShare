import asyncio
from types import SimpleNamespace

from helper_func import decode, encode, esc, get_file_details, get_readable_time, humanbytes


def test_encode_decode_roundtrip():
    raw = "get-123456789-987654321"
    encoded = asyncio.run(encode(raw))
    assert "=" not in encoded
    assert asyncio.run(decode(encoded)) == raw


def test_decode_tolerates_missing_padding():
    raw = "rget-100-200"
    encoded = asyncio.run(encode(raw))
    assert asyncio.run(decode(encoded.rstrip("="))) == raw


def test_esc_escapes_html():
    assert esc('<b>"x" & y</b>') == "&lt;b&gt;&quot;x&quot; &amp; y&lt;/b&gt;"
    assert esc(None) == ""


def test_humanbytes():
    assert humanbytes(0) == ""
    assert humanbytes(1024) == "1.0 KB"
    assert humanbytes(1536) == "1.5 KB"


def test_get_readable_time():
    assert get_readable_time(0) == "0s"
    assert get_readable_time(61) == "1m:1s"
    assert get_readable_time(3661) == "1h:1m:1s"
    assert get_readable_time(90061) == "1d:1h:1m:1s"


def test_get_file_details_fallbacks():
    message = SimpleNamespace(
        document=None, video=None, audio=None, voice=None, video_note=None,
        animation=None, sticker=None, photo=[{"file_id": "x"}],
    )
    name, size, mime = get_file_details(message)
    assert name == "Photo"
    assert size == 0
    assert mime == ""

    empty = SimpleNamespace(
        document=None, video=None, audio=None, voice=None, video_note=None,
        animation=None, sticker=None, photo=None,
    )
    assert get_file_details(empty)[0] == "File"
