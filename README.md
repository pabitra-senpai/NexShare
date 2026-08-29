<h1 align="center">✦ Nex Share Bot ✦</h1>

<p align="center">
  A fast, secure, self-hosted Telegram file storage &amp; link-sharing bot — built with Pyrogram.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Pyrogram-2.0.105-2CA5E0?logo=telegram&logoColor=white">
  <img src="https://img.shields.io/badge/Database-MongoDB-47A248?logo=mongodb&logoColor=white">
  <img src="https://img.shields.io/badge/Deploy-Docker%20%7C%20Render-informational">
  <img src="https://img.shields.io/badge/License-MIT-green">
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-deploy-on-render">Deploy</a> •
  <a href="#-config-variables">Config</a> •
  <a href="#-commands">Commands</a> •
  <a href="#-credits">Credits</a>
</p>

---

## 📖 About

**Nex Share Bot** stores files in a private Telegram channel and hands out secure, shareable links for them. Anyone with the link gets the file back from the bot instantly — no channel invites, no manual uploads. It's built for creators, communities, and archive channels that need a clean, controllable way to distribute files at scale.

## ✨ Features

- 🔗 **Instant Link Generation** — Forward a file, get a permanent share link back.
- 📦 **Batch Links** — Bundle a whole range of posts into a single shareable link (`/batch`, `/rbatch`).
- 🗂️ **/files — Your Link History** — every link an admin generates (via `/genlink`, `/batch`, `/rbatch`, or just sending a file) is indexed against that admin; `/files` gives a paginated list to reopen, re-share, or forget old links without digging through chat history.
- ⏳ **Auto-Delete Delivery** — Delivered files self-destruct from the user's chat after a configurable timer, keeping shares temporary and secure.
- 🔒 **Force Subscribe** — Require users to join your channel before unlocking any file.
- 🎨 **Fully Customisable** — Welcome message, force-sub message, captions, and start image are all configurable without touching code.
- 📊 **User Database & Stats** — Every user is logged in MongoDB for `/users` stats and targeted broadcasting.
- 📢 **Broadcast System** — Push an announcement to every user with `/broadcast`, with live delivery stats.
- ♻️ **Live Restart** — Owner can hot-restart the bot from Telegram with `/restart`, no server access needed.
- 🔁 **Keep-Alive Ping** — Optional self-pinging to avoid cold starts / spin-down on free hosting tiers.
- 🩺 **Health-Check Web Server** — Built-in aiohttp server so uptime monitors and Render/Railway health checks pass.
- 👨‍💻 **24x7 Developer Service** — Actively maintained and supported.

## ⚙️ How It Works

1. An **admin** sends or forwards a file to the bot in a private chat.
2. The bot silently copies it into your private **DB Channel** and encodes the message ID as a Base64 string.
3. A shareable link is generated: `https://t.me/<bot_username>?start=<encoded_id>`.
4. Any **user** who opens the link is checked against the Force Subscribe channel (if enabled), then receives a copy of the file.
5. The delivered copy auto-deletes after `FILE_AUTO_DELETE` seconds, so shared content doesn't linger in a user's chat.

## 🛠 Tech Stack

| Component | Technology |
|---|---|
| Bot Framework | [Pyrogram](https://docs.pyrogram.org/) 2.x + TgCrypto + Pyromod |
| Language | Python 3.10 |
| Database | MongoDB (via `pymongo` / `dnspython`) |
| Web Server | aiohttp (health checks + keep-alive endpoint) |
| Deployment | Docker, Render, Railway, or any Heroku-style `Procfile` host |

## 📂 Project Structure

```
NEXSHARE-exp/
├── bot.py                    # Core Bot client — startup checks, web server, keep-alive
├── main.py                   # Entry point
├── config.py                  # Environment-based configuration & logging
├── helper_func.py             # Encoding/decoding, force-sub check, readable time
├── database/
│   └── database.py            # MongoDB user database logic
├── plugins/
│   ├── start.py                # /start, /users, /broadcast
│   ├── link_generator.py       # /genlink, /batch, /rbatch, /cancel
│   ├── channel_post.py         # Auto-index admin-sent files into the DB channel
│   ├── files.py                  # /files — per-admin generated-link history
│   ├── setcmd.py                 # /setcmd — push the "/" command menu to Telegram (owner only)
│   ├── route.py                  # aiohttp routes (health check page)
│   ├── restart.py                # /restart — live in-place restart
│   ├── user_id.py                # /id
│   └── useless.py                # /uptime & default auto-reply
├── logo/                        # Bot branding assets
├── .env.example                 # Template for environment variables
├── Dockerfile
├── Procfile
└── requirements.txt
```

## 🚀 Setup

### Prerequisites

- A **Bot Token** from [@BotFather](https://t.me/botfather)
- **API ID** and **API Hash** from [my.telegram.org](https://my.telegram.org/)
- A **MongoDB** database — free tier works fine via [MongoDB Atlas](https://cloud.mongodb.com/)
- A **private channel** to act as file storage (the "DB Channel")
- A **log channel** for startup/shutdown/error messages
- *(Optional)* A **Force Subscribe channel**

### Permissions checklist

- ✅ Add the bot to the **DB Channel** as admin with full permissions.
- ✅ Add the bot to the **Force Sub Channel** as admin with *"Invite Users via Link"* permission, if force-sub is enabled.
- ✅ Add the bot to the **Log Channel** as admin so it can post status updates.

### Local install

```bash
git clone https://github.com/pabitra-senpai/NEXSHARE.git
cd NEXSHARE
pip install -r requirements.txt
cp .env.example .env    # fill in your values
python3 main.py
```

## 🐳 Deploy on Render

1. Fork this repository.
2. Go to [render.com](https://render.com) and create a new **Web Service**.
3. Connect your forked GitHub repo.
4. Set the environment to **Docker** (the included `Dockerfile` handles the rest).
5. Add all required variables from the [Config Variables](#-config-variables) section below.
6. Deploy!

> ⚠️ **Note:** Render's free instances spin down after inactivity. Set `KEEP_ALIVE_URL` to your deployed app's URL to minimize cold starts.

Prefer Docker or a Heroku-style platform instead? Use:

```bash
docker build -t nex-share-bot .
docker run --env-file .env nex-share-bot
```

The included `Procfile` (`worker: python3 main.py`) also works out of the box on Railway, Heroku, or similar.

## 🔧 Config Variables

<details><summary><b>Click to expand full list</b></summary>

| Variable | Required | Description |
|---|:---:|---|
| `BOT_TOKEN` | ✅ | From [@BotFather](https://t.me/botfather) |
| `API_ID` | ✅ | From [Telegram Auth](https://my.telegram.org/) |
| `API_HASH` | ✅ | From [Telegram Auth](https://my.telegram.org/) |
| `OWNER_ID` | ✅ | Your Telegram user ID |
| `DB_URL` | ✅ | Your [MongoDB](https://cloud.mongodb.com/) connection string |
| `DB_NAME` | ✅ | Your MongoDB database name |
| `LOG_CHANNEL` | ✅ | Log channel ID (bot must be admin) |
| `CHANNEL_ID` | ✅ | DB/storage channel ID (bot must be admin) |
| `FORCE_SUB_CHANNEL` | Optional | Force-subscribe channel ID |
| `ADMINS` | Optional | Space-separated list of admin Telegram IDs |
| `FILE_AUTO_DELETE` | Optional | Auto-delete time in seconds (default: `300`) |
| `PORT` | Optional | Web server port (default: `8080`) |
| `TG_BOT_WORKERS` | Optional | Number of bot workers (default: `4`) |
| `PROTECT_CONTENT` | Optional | `True`/`False` — protect forwarded files (default: `False`) |
| `DISABLE_CHANNEL_BUTTON` | Optional | `True`/`False` — hide share button on DB channel posts (default: `True`) |
| `KEEP_ALIVE_URL` | Optional | Your deployed app URL, to prevent spin-down on free hosts |
| `START_IMAGE` | Optional | Direct image URL shown on the start message |
| `START_MESSAGE` | Optional | Custom welcome message |
| `FORCE_SUB_MESSAGE` | Optional | Custom force-subscribe prompt |
| `CUSTOM_CAPTION` | Optional | Custom caption template applied to shared files |

</details>

### Message placeholders ("fillings")

<details><summary><b>Start / Force-Sub messages</b></summary>

| Placeholder | Description |
|---|---|
| `{first}` | User's first name |
| `{last}` | User's last name |
| `{id}` | User's Telegram ID |
| `{mention}` | Clickable mention of the user |
| `{username}` | User's @username |

</details>

<details><summary><b>Custom captions</b></summary>

| Placeholder | Description |
|---|---|
| `{filename}` | Name of the shared file |
| `{previouscaption}` | The file's original caption |

</details>

<details><summary><b>Uptime message</b></summary>

| Placeholder | Description |
|---|---|
| `{uptime}` | Bot's current uptime |

</details>

## 🤖 Commands

```
start     - Start the bot, or retrieve shared post(s) via a link
genlink   - Create a share link for a single post
batch     - Create a share link for a range of posts
rbatch    - Create a share link with restrictions (reversed range)
files     - Browse links you've generated (admin only, paginated)
users     - View bot/database statistics
broadcast - Broadcast a message to every bot user
uptime    - Check bot uptime & latency
id        - Get your Telegram user/chat ID
restart   - Hot-restart the bot (owner only)
cancel    - Cancel any ongoing batch task
setcmd    - Push the command menu to Telegram (owner only)
```

## ⚠️ Disclaimer

This bot is intended for sharing content you own or have the right to distribute. You are responsible for complying with Telegram's Terms of Service and applicable copyright law in how you use it.

## 📄 License

Licensed under the [MIT License](LICENSE).

## 🙌 Credits

- **Developer:** [@pabitra_senpai](https://t.me/pabitra_senpai)

<p align="center"><i>⚡ Powered by @AnidubflixHouse</i></p>
