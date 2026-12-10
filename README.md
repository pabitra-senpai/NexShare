<div align="center">

# NexShare

**A self-hosted Telegram file-storage and share-link bot.**

Turn files in a private channel into clean, revocable links — delivered instantly to anyone who opens them.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pyrofork](https://img.shields.io/badge/Pyrofork-Pyrogram%20fork-2CA5E0?logo=telegram&logoColor=white)](https://github.com/Mayuri-Chan/pyrofork)
[![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![aiohttp](https://img.shields.io/badge/aiohttp-web%20server-2F4F4F?logo=aiohttp&logoColor=white)](https://docs.aiohttp.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Features](#features) · [How it works](#how-it-works) · [Quick start](#quick-start) · [Configuration](#configuration) · [Commands](#commands) · [Deployment](#deployment) · [License](#license)

</div>

---

## Overview

NexShare stores your files in a **private Telegram channel** and generates a shareable `t.me` link for each one. Clicking the link delivers the file straight into the user's chat — no channel invite, no manual forwarding, no public exposure of your storage channel.

It is built for creators, communities and archive channels that need a controlled way to distribute files at scale. Links stay valid as long as the underlying file exists, and admins can revoke a link (and delete its file) at any time.

### What makes it different

- **Private by design** — the storage channel never appears in the share link.
- **Temporary delivery** — files sent to users auto-delete after a configurable delay.
- **Revocable links** — revoke a link from the admin's link history; the stored file is removed too.
- **Force-subscribe gate** — optionally require users to join a channel before downloading.
- **Single file, batch or restricted batch links** with one consistent workflow.

## Features

- **Single-link generation** — send or forward a file and get a share link back (`/genlink`, or just upload a file).
- **Batch links** — bundle a range of storage-channel posts into one link (`/batch`).
- **Restricted batch links** — reversed-range batches whose delivered files cannot be forwarded or saved (`/rbatch`).
- **Link history** — `/files` lists every link you generated, paginated, with **Get File**, **Share** and **Revoke** actions.
- **Auto-delete delivery** — delivered copies disappear after `FILE_AUTO_DELETE` seconds (default: 5 minutes).
- **Force subscribe** — users must join a channel before redeeming a link; admins are exempt.
- **Custom branding** — welcome message, force-sub prompt, caption and start image are all configurable via environment variables.
- **User database** — every user who starts the bot is recorded in MongoDB; `/users` reports the total.
- **Broadcast** — admins can push any message to every known user with live delivery statistics (`/broadcast`).
- **Live restart** — owner can restart the process from Telegram with `/restart` — no SSH required.
- **Health endpoint & keep-alive** — an aiohttp web server serves a `GET /` health page; optional self-pinging avoids cold starts on free hosts.

## How it works

1. An admin sends or forwards a file to the bot in a private chat.
2. The bot copies it into the private **DB/storage channel** and encodes its message ID as a Base64 payload.
3. A link is generated: `https://t.me/<bot_username>?start=<encoded_payload>`.
4. A user opens the link. If force-subscribe is enabled, membership is checked first.
5. The bot copies the stored file to the user's chat. The copy auto-deletes after `FILE_AUTO_DELETE` seconds; the stored original stays until an admin revokes it.

> A link is not a database lookup — it is an encoded channel message ID. That means links keep working even if MongoDB is temporarily unavailable. MongoDB only powers the user list and the admin-facing link index.

**Link payloads**

| Link type | Encoded payload | Range | Forward/save protection |
|---|---|---|---|
| Single | `get-<id>` | one post | follows `PROTECT_CONTENT` |
| Batch | `get-<start>-<end>` | ascending range | follows `PROTECT_CONTENT` |
| Restricted batch | `rget-<start>-<end>` | descending range | always on |

## Architecture

| Layer | Technology |
|---|---|
| Telegram API | [Pyrofork](https://github.com/Mayuri-Chan/pyrofork) (Pyrogram-based MTProto framework) + TgCrypto |
| Language | Python 3.10+ |
| Database | MongoDB via `pymongo` / `dnspython` |
| Web server | `aiohttp` (`GET /` health page) |
| Deployment | Docker, Render, Railway, or any host supporting a `Procfile` |

```text
NexShare/
├── bot.py                    # Bot client, startup checks, web server, keep-alive
├── main.py                   # Entry point
├── config.py                 # Environment-driven configuration
├── helper_func.py            # Encode/decode, force-sub check, formatting helpers
├── tasks.py                  # Central registry for cancellable tasks
├── database/
│   └── database.py           # MongoDB collections: users, files
├── plugins/
│   ├── __init__.py           # aiohttp application factory
│   ├── route.py              # Health-check routes (/ and /healthz)
│   ├── start.py              # /start, link redemption, /users, /broadcast
│   ├── link_generator.py     # /genlink, /batch, /rbatch, /cancel
│   ├── channel_post.py       # Auto-index uploaded files into the DB channel
│   ├── files.py              # /files — paginated link history + callbacks
│   ├── cbb.py                # /start buttons: About, Help, Commands
│   ├── setcmd.py             # /setcmd — publish Telegram's "/" menu
│   ├── restart.py            # /restart — hot restart (owner)
│   ├── user_id.py            # /id
│   └── useless.py            # /uptime and unauthorized-user reply
│   └── roadmap.py            # /roadmap — publish the roadmap to a channel
├── utils.py                  # Pure helpers (easy to unit test)
├── roadmap.py                # ROADMAP.md parser + HTML renderer
├── ROADMAP.md                # Single source of truth for the feature roadmap
├── .env.example              # Configuration template
├── .dockerignore             # Keeps secrets out of Docker images
├── Dockerfile
├── Procfile
├── requirements.txt          # Pinned dependency ranges
├── requirements-dev.txt      # pytest
├── tests/                    # Unit tests
├── .github/workflows/ci.yml  # Syntax check + pytest
├── CONTRIBUTING.md
├── SECURITY.md
└── LICENSE
```

## Quick start

### Prerequisites

- A bot token from [@BotFather](https://t.me/BotFather)
- `API_ID` and `API_HASH` from [my.telegram.org](https://my.telegram.org/)
- A MongoDB database — the free tier of [MongoDB Atlas](https://www.mongodb.com/atlas) is enough
- A **private channel** for file storage (the DB channel)
- A **log channel** for startup/shutdown notices
- Optional: a channel for force-subscribe

### Telegram setup

1. Add the bot as **admin with full permissions** to the DB channel.
2. Add it as **admin** to the log channel so it can post status messages.
3. If force-subscribe is enabled, add it as admin to that channel with **Invite Users via Link** permission.

### Install and run

```bash
git clone https://github.com/pabitra-senpai/NexShare.git
cd NexShare
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and fill in real values
python3 main.py
```

The bot starts a web server on `0.0.0.0:$PORT` (default `8080`). Open `http://localhost:8080/` for a simple health page, or `http://localhost:8080/healthz` for JSON health that also pings MongoDB.

Configuration is validated at startup: missing or placeholder values for required variables produce a clear error instead of a cryptic traceback.

## Configuration

All settings are read from `.env` at startup. See [`.env.example`](.env.example) for a copy-paste template.

| Variable | Required | Default | Description |
|---|:---:|---|---|
| `BOT_TOKEN` | Yes | — | Bot token from @BotFather |
| `API_ID` | Yes | — | Telegram API ID |
| `API_HASH` | Yes | — | Telegram API hash |
| `OWNER_ID` | Yes | — | Your numeric Telegram user ID |
| `DB_USER` | Yes* | — | MongoDB username (recommended — auto URL-encoded) |
| `DB_PASSWORD` | Yes* | — | MongoDB password (any characters allowed; encoded automatically) |
| `DB_HOST` | Yes* | — | Atlas hostname, e.g. `nexshare-cluster.xxxxx.mongodb.net` |
| `DB_URL` | No | — | Alternative: a complete, already-encoded connection string |
| `DB_NAME` | No | `file_sharebot` | MongoDB database name |

\* Either supply `DB_USER` + `DB_PASSWORD` + `DB_HOST`, **or** a ready `DB_URL`. The three-variable form is safer because the bot handles escaping.
| `LOG_CHANNEL` | Yes | — | Log channel ID; bot must be admin |
| `CHANNEL_ID` | Yes | — | Private storage channel ID; bot must be admin |
| `FORCE_SUB_CHANNEL` | No | `0` disables it | Channel users must join; admins bypass the check |
| `ADMINS` | No | owner only | Space-separated additional admin user IDs |
| `FILE_AUTO_DELETE` | No | `300` | Seconds before a delivered file is deleted |
| `PORT` | No | `8080` | Web server / health-check port |
| `TG_BOT_WORKERS` | No | `4` | Pyrofork worker count |
| `MAX_BATCH_SIZE` | No | `1000` | Maximum posts a batch link may contain |
| `PROTECT_CONTENT` | No | `False` | `True` to block forwarding/saving of delivered files |
| `DISABLE_CHANNEL_BUTTON` | No | `True` | `True` removes buttons from storage-channel posts; `False` adds a Share URL button |
| `KEEP_ALIVE_URL` | No | empty | Public app URL to ping every 5 minutes (free hosts) |
| `START_IMAGE` | No | bundled default | Direct image URL for the `/start` photo |
| `START_MESSAGE` | No | built-in | Welcome message shown by `/start` |
| `FORCE_SUB_MESSAGE` | No | built-in | Message shown when a user has not joined |
| `CUSTOM_CAPTION` | No | built-in | Caption template applied to shared documents |
| `POWERED_BY` | No | `@pabitra_senpai` | Branding line used in built-in messages |
| `UPDATES_CHANNEL` | No | `Nex_Botz` | Username shown on the Updates button |
| `ROADMAP_CHANNEL` | No | `UPDATES_CHANNEL` | Where `/roadmap` publishes (username or numeric ID) |
| `DEVELOPER_NAME` | No | `@pabitra_senpai` | Name shown on the About page |
| `DEVELOPER_URL` | No | developer profile | Link on the About page |
| `HOSTING_PROVIDER` | No | `Self-hosted` | Hosting label on the About page |
| `DELIVERY_STICKER` | No | empty | Optional sticker file_id sent after delivery |

> Channel IDs are numeric and usually start with `-100`. Set `FORCE_SUB_CHANNEL=0` to run without force-subscribe.

### Message placeholders

`START_MESSAGE` and `FORCE_SUB_MESSAGE` support:

| Placeholder | Value |
|---|---|
| `{first}` | User's first name |
| `{last}` | User's last name |
| `{username}` | `@username`, or `None` if unset |
| `{mention}` | Clickable user mention |
| `{id}` | User's Telegram ID |

`CUSTOM_CAPTION` supports `{filename}` and `{previouscaption}` (applied to documents).

## Commands

| Command | Who | Description |
|---|---|---|
| `/start` | Everyone | Welcome message, or redeem a share link |
| `/users` | Everyone | Total registered users and bot status |
| `/uptime` | Everyone | Uptime and database ping |
| `/id` | Everyone | Your Telegram user ID |
| `/genlink` | Admins | Create a link for a single post (interactive) |
| `/batch` | Admins | Create a link for an ascending range of posts |
| `/rbatch` | Admins | Create a protected link for a descending range |
| `/files` | Admins | Browse, reopen, share or revoke your generated links |
| `/broadcast` | Admins | Reply to a message with this to send it to all users |
| `/roadmap` | Admins | Render `ROADMAP.md` and publish/update it in the roadmap channel; `/roadmap here` previews it |
| `/cancel` | Admins | Abort an active interactive task |
| `/restart` | Owner | Hot-restart the bot process |
| `/setcmd` | Owner | Publish the public command menu to Telegram |

The link generators are interactive: the bot asks you to forward the first/last post from the DB channel (with quotes) or paste its `t.me` link. Each prompt times out after 60 seconds; `/cancel` aborts early.

Only the public commands are published by `/setcmd`; admin and owner commands still work when typed manually.

## Deployment

### Docker

```bash
docker build -t nexshare .
docker run --env-file .env -p 8080:8080 nexshare
```

### Render / Railway / Heroku-style hosts

1. Fork this repository.
2. Create a **Web Service**, connect your fork, and select the **Docker** environment (the included `Dockerfile` is used automatically).
3. Add every variable from the [Configuration](#configuration) table.
4. Set `KEEP_ALIVE_URL` to your app's public URL to reduce cold starts on free tiers.
5. Deploy. `GET /` returns a health page and `GET /healthz` returns JSON with MongoDB status.

The image runs as an unprivileged user and a `.dockerignore` keeps `.env`, sessions and `.git` out of the build context. The `Procfile` (`worker: python3 main.py`) also works on Railway, Heroku and similar platforms.

## Security and responsible use

- Only share content you own or are authorized to distribute. You are responsible for complying with Telegram's Terms of Service and applicable copyright law.
- Keep `.env` private — it is tracked by `.gitignore` and contains your bot token and database credentials.
- `PROTECT_CONTENT=True` and restricted batch links prevent ordinary forwarding/saving, but they are not a substitute for access control: anyone with a link can open it. Revoke the link to cut off access.
- Revoking a link **permanently deletes** the underlying message(s) from the storage channel and removes the index entry. This cannot be undone.

## Roadmap

[`ROADMAP.md`](ROADMAP.md) is the single source of truth for planned, in-progress and shipped features. Admins run `/roadmap` to render it into `ROADMAP_CHANNEL` (defaults to the updates channel). The bot remembers the published message ID in MongoDB, so later runs **edit the same pinned post** instead of creating duplicates. `/roadmap here` previews the formatted output without publishing.

Keep the channel's pinned master post in sync by moving items between the `## ✅ Shipped`, `## 🚧 In Progress`, `## 📋 Planned`, `## 💡 Ideas` and `## ❌ Dropped` sections and re-running `/roadmap`.

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

Tests use dummy credentials from `tests/conftest.py`, so no real bot token or MongoDB instance is needed. GitHub Actions runs the same tests and a syntax check on every push and pull request to `main`.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow; security issues should follow [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

<div align="center">

Built by [@pabitra_senpai](https://t.me/pabitra_senpai) · Updates at [@Nex_Botz](https://t.me/Nex_Botz)

</div>
