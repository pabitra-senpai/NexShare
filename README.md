<p align="center">
  <img src="logo/Nex-Share-Bot-logo.png" alt="Nex Share Bot Logo" width="180">
</p>

<h1 align="center">Nex Share Bot</h1>

### _Features_
<b><i>
- Fully Customisable
- Auto Delete Added
- Developer Service 24x7
- Multiple Posts in One Link
- Create Links with Restrictions
- Customisable Welcome and Force Subscribe Messages
</b></i>

### _Setup_
<b><i>
- Add the Bot to Database Channel with all Permission
- Add bot to ForceSub Channel as Admin with Invite Users via Link Permission if you Enabled ForceSub
</b></i>

### _Config Variables_

<details><summary><b>Variables</summary></b></summary>

* [`API_ID`] - _**From  <a href='https://my.telegram.org/'>Telegram Auth**_</a>
* [`API_HASH`] - _**From <a href='https://my.telegram.org/'>Telegram Auth**_</a>
* [`BOT_TOKEN`] - _**From <a href='https://t.me/botfather'>BotFather**_</a>
* [`DB_URL`] - _**Your <a href='https://cloud.mongodb.com/'> MongoDB Url**_</a>
* [`DB_NAME`] - _**Your <a href='https://cloud.mongodb.com/'>MongoDB Database Name**_</a>
* [`OWNER_ID`] - _**Your Telegram ID**_
* [`ADMINS`] - _**Space separated list of Admin Telegram IDs**_
* [`LOG_CHANNEL`] - _**Your Log Channel ID (bot must be admin)**_
* [`CHANNEL_ID`] - _**Your DataBase Channel ID**_
* [`FORCE_SUB_CHANNEL`] - _**Your ForceSub Channel ID**_
* [`FILE_AUTO_DELETE`] - _**File Auto Delete time, value in seconds (default: 300)**_
* [`PORT`] - _**Web server port (default: 8080)**_
* [`TG_BOT_WORKERS`] - _**Number of bot workers (default: 4)**_
* [`PROTECT_CONTENT`] - _**True / False — Protect forwarded files (default: False)**_
* [`DISABLE_CHANNEL_BUTTON`] - _**True / False — Disable share button on DB channel posts (default: True)**_
* [`KEEP_ALIVE_URL`] - _**Your Render app URL to prevent spin down**_
* [`START_IMAGE`] - _**Direct image URL shown on start message (optional, has default)**_
* [`START_MESSAGE`] - _**Custom start message (optional)**_
* [`FORCE_SUB_MESSAGE`] - _**Custom force subscribe message (optional)**_
* [`CUSTOM_CAPTION`] - _**Custom caption for files (optional)**_

</details>

### _Fillings_

<details><summary><b><i>Start Messages</i></summary></b></summary>

* `{first}` - _**User first name**_
* `{last}` - _**User last name**_
* `{id}` - _**User ID**_
* `{mention}` - _**Mention the user**_
* `{username}` - _**Username**_
</details>

<details><summary><b>Custom Captions</summary></b></summary>

* `{filename}` - _**Name of File**_
* `{previouscaption}` - _**Original Caption**_
</details>

<details><summary><b><i>Custom Starts</i></summary></b></summary>

* `{uptime}` - _**Bot Uptime**_
</details>

### _Commands_

```
start - Start the bot or get post(s)
genlink - Create link for one post
batch - Create link for multiple posts
rbatch - Create link with restrictions
uptime - Check bot uptime
users - Get bot statistics
broadcast - Broadcast messages to users
restart - Restart the bot
cancel - Cancel any ongoing task
```

### _Deploy on Render_

<b><i>
1. Fork this repository
2. Go to https://render.com and create a new Web Service
3. Connect your GitHub repo
4. Set Environment as Docker
5. Add all required environment variables from Config Variables section above
6. Deploy!
</b></i>

> ⚠️ **Note:** Free instances on Render spin down after inactivity. Set `KEEP_ALIVE_URL` to your app's URL to minimize cold starts.

### _Credits_

<b><i>
- Developer: <a href="https://t.me/MyselfNeon">@MyselfNeon</a>
- Channel: <a href="https://t.me/NeonFiles">@NeonFiles</a>
</b></i>
