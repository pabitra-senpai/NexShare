# Security Policy

## Supported versions

Security fixes are applied to the `main` branch. Please update to the latest commit before reporting an issue.

## Reporting a vulnerability

Use GitHub's **Report a vulnerability** button on the repository's Security tab so the report stays private. Include:

- what an attacker could do,
- the steps or payload needed to reproduce it,
- affected configuration (e.g. force-subscribe on/off),
- relevant log lines with tokens, chat IDs and connection strings redacted.

Please do not open a public issue for an unpatched vulnerability. You should receive an acknowledgement within a few days.

## Handling secrets

- `.env` holds your bot token, API hash and MongoDB credentials. It is gitignored and excluded from Docker builds by `.dockerignore`.
- If a token or database URL is ever committed or shared, **revoke it immediately** with @BotFather / your MongoDB provider and replace it everywhere it is deployed.
- Bots should run with the minimum Telegram permissions required. The storage and log channels should be private.
- Share links are bearer credentials: anyone holding a link can redeem it. Use `/files` → **Revoke** to invalidate a link, and enable `PROTECT_CONTENT` where appropriate.
