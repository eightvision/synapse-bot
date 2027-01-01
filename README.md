# Synapse — Discord bot

A Discord bot with fun, games, moderation, and utility commands —
migrated to **discord.py 2.7.1** on **Python 3.12**, managed with
[uv](https://docs.astral.sh/uv/) only (no pip / venv / requirements.txt).

Commands are currently **slash-only** (`/help`, `/ping`, …); prefix
commands are disabled for now (see `SynapseBot.process_commands`).
Owner commands are gated by the `OWNER_IDS` env var.

## Setup

Prerequisites: [uv](https://docs.astral.sh/uv/getting-started/installation/)
and a Discord bot token.

```bash
uv sync                                    # create .venv from uv.lock
cp .env.example .env                       # then edit .env
uv run python main.py
```

`.env` variables: `DISCORD_TOKEN` (required), `LOG_WEBHOOK_URL`,
`REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` (only for `/meme`), `OWNER_IDS`
(comma-separated user IDs).

> **Developer Portal:** no privileged intents are required in slash-only
> mode. (Re-enabling prefixes later needs the Message Content intent
> both in code and in the portal.)

## Commands

- **Fun:** `cat`, `meme`, `me_irl`, `joke`, `lyrics`, `wiki`, `search`,
  `qr`, `emojify`, `color` (aliases `hex`, `colour`)
- **Games:** `tictactoe` (`ttt`, bot or friend via buttons), `rps` (buttons),
  `toss` (`flip`), `poll` (native Discord poll)
- **Moderation:** `kick`, `ban`, `unban`, `mute`, `unmute`, `purge` (`clear`, `c`)
- **Info:** `ping`, `whois` (`userinfo`)
- **Owner:** `servers`, `test` (see `/help` too)

## Migration notes

This repo is `eightvision/synapse-bot` (formerly R.BSOD), modernized phase-by-phase
(see `docs/TASKS.md` and `docs/CHANGELOG.md`). Removed as dead:
the Flask keep-alive server, YouTube Together (`startYT`), and the
`wasted` command (`some-random-api.ml` is defunct).

Architecture and operations: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md),
[`docs/SYSTEM_DESIGN.md`](docs/SYSTEM_DESIGN.md),
[`docs/IMPLEMENTATION.md`](docs/IMPLEMENTATION.md),
[`docs/HANDOFF.md`](docs/HANDOFF.md).

Top.gg listing (historical): https://top.gg/bot/860523436224675861
