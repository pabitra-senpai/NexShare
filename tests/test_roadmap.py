from roadmap import parse_roadmap, render_roadmap

SAMPLE = """# NexShare Roadmap

Last updated: 10-Dec-2026

## ✅ Shipped

- **F-01** — Async MongoDB queries
- **F-02** — Config validation

## 🚧 In Progress

- **F-10** — Roadmap command

## 📋 Planned

- **P-01** — `/post` command
"""


def test_parse_roadmap():
    updated, sections = parse_roadmap(SAMPLE)
    assert updated == "10-Dec-2026"
    assert sections["✅ Shipped"] == [
        ("F-01", "Async MongoDB queries"),
        ("F-02", "Config validation"),
    ]
    assert sections["🚧 In Progress"] == [("F-10", "Roadmap command")]
    assert sections["📋 Planned"] == [("P-01", "`/post` command")]


def test_render_roadmap():
    rendered = render_roadmap(SAMPLE)
    assert "📌 <b>NexShare Roadmap</b>" in rendered
    assert "10-Dec-2026" in rendered
    assert "✅ Shipped" in rendered
    assert "<code>F-01</code> — Async MongoDB queries" in rendered
    assert "🚧 In Progress" in rendered
    assert "📋 Planned" in rendered


def test_render_escapes_html():
    rendered = render_roadmap("## 📋 Planned\n- **P-99** — use <b> & tags\n")
    assert "&lt;b&gt;" in rendered
    assert "&amp;" in rendered
