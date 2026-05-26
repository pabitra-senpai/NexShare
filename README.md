<h2 align="center">
    <i>FileShare-Bot</i>
</h2>

<img src="https://files.catbox.moe/uji1w4.png" alt="logo" target="/blank">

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
* [`DB_URL`] - _**Your<a href='https://cloud.mongodb.com/'> MongoDB Url**_</a>
* [`DB_NAME`] - _**Your <a href='https://cloud.mongodb.com/'>MongoDB database Name**_</a>
* [`OWNER_ID`] _**Your Telegram Id**_
* [`FILE_AUTO_DELETE`] _**File Auto Delete, value in seconds**_
* [`CHANNEL_ID`] _**Your DataBase Channel ID**_
* [`FORCE_SUB_CHANNEL`] _**Your ForseSub Channel ID**_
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
clean - Clean/clear all files from database channel
restart - Restart the bot
```
