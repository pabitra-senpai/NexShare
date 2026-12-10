from utils import id_range, kind_label, truncate


def test_id_range_ascending():
    assert id_range(10, 13) == [10, 11, 12, 13]


def test_id_range_descending():
    assert id_range(13, 10) == [13, 12, 11, 10]


def test_id_range_single():
    assert id_range(7, 7) == [7]


def test_truncate():
    assert truncate("short.bin") == "short.bin"
    assert truncate("a" * 40) == "a" * 25 + "..."
    assert truncate(None) == "Unknown"


def test_kind_label():
    assert kind_label("single") == ""
    assert kind_label("batch") == "📦 "
    assert kind_label("rbatch") == "🔐 "
    assert kind_label("unknown") == ""
