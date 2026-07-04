<h1 align="center">✦ Nex Share ✦</h1>

<p align="center">
  A fast, secure, and self-hosted Telegram file storage &amp; link-sharing bot built with Pyrogram.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Pyrogram-2.0.105-2CA5E0?logo=telegram&logoColor=white">
  <img src="https://img.shields.io/badge/Database-MongoDB-47A248?logo=mongodb&logoColor=white">
  <img src="https://img.shields.io/badge/License-MIT-green">
</p>

---

## 📖 About

**Nex Share** is a Telegram bot that lets you store files in a private channel and generate secure, shareable links for them. Anyone with the link can retrieve the file directly from the bot — no need to add them to your channel. It comes with force-subscribe protection, batch link generation, temporary file delivery with auto-delete, and a simple broadcast system for admins.

## ✨ Features

- 📥 **Instant Link Generation** — Forward any file to the bot and get a permanent share link back.
- 📦 **Batch Mode** — Generate a single link for a range of files (`/batch`, `/rbatch`).
- 🔗 **Single File Links** — Generate a link for one specific post (`/genlink`).
- ⏳ **Auto-Delete Delivery** — Files sent to users are automatically deleted after a configurable time for security.
- 🔒 **Force Subscribe** — Require users to join your channel before they can access files.
- 📊 **User Database** — Tracks users in MongoDB for stats and broadcasting.
- 📢 **Broadcast System** — Send a message to every bot user with one command.
- 🔁 **Keep-Alive Support** — Optional self-ping to stay awake on free hosting tiers.
- 🐳 **Docker Ready** — Ships with a `Dockerfile` and `Procfile` for quick deployment.

## 🛠 Tech Stack

| Component | Technology |
|---|---|
| Bot Framework | [Pyrogram](https://docs.pyrogram.org/) + TgCrypto |
| Language | Python 3.10 |
| Database | MongoDB (via `pymongo`) |
| Web Server | aiohttp (for health checks / keep-alive) |
| Deployment | Docker / Heroku-style `Procfile` |

## 📂 Project Structure

```
NEXSHARE-exp/
├── bot.py                  # Core Bot client class
├── main.py                 # Entry point
├── config.py                # Environment-based configuration
├── helper_func.py           # Encoding, decoding & force-sub helpers
├── database/
│   └── database.py          # MongoDB user database logic
├── plugins/
│   ├── start.py              # /start, /users, /broadcast
│   ├── link_generator.py     # /genlink, /batch, /rbatch, /cancel
│   ├── channel_post.py       # Auto-index files posted by admins
│   ├── route.py               # aiohttp web server (health check route)
│   ├── restart.py             # /restart
│   ├── user_id.py             # /id
│   └── useless.py             # /uptime & misc handlers
├── logo/                     # Bot branding assets
├── Dockerfile
├── Procfile
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

- A Telegram **Bot Token** from [@BotFather](https://t.me/BotFather)
- Telegram **API ID** and **API Hash** from [my.telegram.org](https://my.telegram.org)
- A **MongoDB** database (e.g. [MongoDB Atlas](https://www.mongodb.com/atlas))
- A private Telegram **channel** to use as file storage (DB Channel)
- A **log channel** for bot status updates
- *(Optional)* A **force-subscribe channel**

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/NEXSHARE-exp.git
cd NEXSHARE-exp
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example file and fill in your own values:

```bash
cp .env.example .env
```

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Your Telegram bot token |
| `API_ID` / `API_HASH` | Telegram API credentials |
| `OWNER_ID` | Your Telegram user ID |
| `DB_URL` | MongoDB connection string |
| `DB_NAME` | MongoDB database name |
| `LOG_CHANNEL` | Channel ID for bot logs |
| `CHANNEL_ID` | Private channel ID used as file storage |
| `FORCE_SUB_CHANNEL` | Channel users must join before using the bot |
| `FILE_AUTO_DELETE` | Seconds before delivered files are auto-deleted |
| `ADMINS` | Space-separated list of admin user IDs |
| `PORT` | Port for the health-check web server |
| `KEEP_ALIVE_URL` | Optional URL for self-pinging on free hosts |

### 4. Run the bot

```bash
python3 main.py
```

## 🐳 Deployment

### Docker

```bash
docker build -t nex-share-bot .
docker run --env-file .env nex-share-bot
```

### Heroku / Render / Railway

The included `Procfile` runs the bot as a worker process:

```
worker: python3 main.py
```

Simply connect your repository, set the environment variables from `.env.example` in your platform's dashboard, and deploy.

## 🤖 Commands

| Command | Access | Description |
|---|---|---|
| `/start` | Everyone | Start the bot / retrieve a shared file |
| `/genlink` | Admins | Generate a share link for a single file |
| `/batch` | Admins | Generate a link for a range of files |
| `/rbatch` | Admins | Generate a link for a reversed range of files |
| `/cancel` | Admins | Cancel an ongoing batch operation |
| `/broadcast` | Admins | Broadcast a message to all bot users |
| `/users` | Everyone | Show total registered users |
| `/uptime` | Everyone | Show bot uptime |
| `/id` | Everyone | Get your Telegram user/chat ID |
| `/restart` | Owner | Restart the bot |

## 🔐 How It Works

1. An **admin** sends or forwards a file to the bot in private.
2. The bot silently copies it into the private **DB Channel** and encodes the message ID into a Base64 string.
3. A shareable link (`https://t.me/<bot_username>?start=<encoded_id>`) is generated.
4. Any **user** who opens the link is verified against the force-subscribe channel (if set), then receives a copy of the file.
5. Delivered files are automatically deleted from the chat after `FILE_AUTO_DELETE` seconds to keep sharing secure and temporary.

## ⚠️ Disclaimer

This bot is intended for sharing content you own or have the right to distribute. You are responsible for complying with Telegram's Terms of Service and all applicable copyright laws in how you use it.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center"><i>⚡ Powered by @AnidubflixHouse</i></p>
