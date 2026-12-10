# Contributing to NexShare

Thanks for helping improve NexShare. This document covers the local workflow.

## Development setup

```bash
git clone https://github.com/pabitra-senpai/NexShare.git
cd NexShare
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
```

Copy `.env.example` to `.env` and fill in real values only if you want to run the bot itself. Unit tests use dummy values from `tests/conftest.py` and never need real credentials.

## Before opening a pull request

- Keep changes focused: one bug fix or feature per PR.
- Run `pytest` and `python -m compileall -q ...` locally.
- Never commit `.env`, session files (`*.session`), or generated media. CI runs Gitleaks over the full history on every push; if a secret is ever committed, revoke it first, then ask a maintainer to rewrite history.
- Update `README.md` when you add or rename a configuration variable or command.
- Move the corresponding item in `ROADMAP.md` when a feature changes status, then run `/roadmap` to refresh the channel post.
- Do not change hardcoded branding in plugins — use the variables in `config.py` instead.

## Style

- Python 3.10+ syntax is fine; the Docker image uses 3.11.
- Prefer `LOGGER(__name__)` over `print()` and bare `except:` blocks.
- Telegram-side database calls must go through the async wrappers in `database/database.py` so the event loop is never blocked.

## Reporting bugs

Open an issue with reproduction steps, the relevant log lines (with tokens/IDs redacted), and your Python/Pyrofork versions. For security issues, follow [SECURITY.md](SECURITY.md) instead.
