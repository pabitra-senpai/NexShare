# NexShare Roadmap

Last updated: 10-Dec-2026

This file is the single source of truth. The `/roadmap` command renders it and
publishes it to the roadmap channel. Move an item between sections when its
status changes, then run `/roadmap` again.

## ✅ Shipped

- **F-01** — Async MongoDB calls: no more event-loop blocking
- **F-02** — Startup config validation with readable errors
- **F-03** — `GET /healthz` JSON endpoint + Docker HEALTHCHECK
- **F-04** — `/restart` cancels active tasks through a central registry
- **F-05** — `/files`: deduplicated index, compound index, pagination
- **F-06** — Gitleaks secret scanning on every push
- **F-07** — `MAX_BATCH_SIZE` limit on generated and redeemed links
- **F-08** — HTML caption fallback, configurable branding, fixed uptime math
- **F-09** — Public roadmap channel (@Nex_Botz)

## 🚧 In Progress

- **F-10** — `/roadmap` command that renders this file into the channel

## 📋 Planned

- **P-01** — `/post` command: publish formatted announcements with buttons
- **P-02** — Auto-announce newly generated share links in the roadmap channel
- **P-03** — Weekly digest (user count + generated links)
- **P-04** — Per-user rate limit on `/start` to avoid FloodWait abuse
- **P-05** — Optional link expiry (TTL) per generated link
- **P-06** — Admin web dashboard for stats and link management
- **P-07** — Album / multi-file upload support

## 💡 Ideas

- **I-01** — Localisation of built-in messages
- **I-02** — Backup and restore of the link index
- **I-03** — Short-link vanity slugs instead of Base64 payloads

## ❌ Dropped

- **D-01** — Pydantic settings model (replaced by simpler env validation)
