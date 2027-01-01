# Handoff

## Status
**Migration merged to `master`** (PR #2; follow-ups via PRs to `master`,
e.g. PR #3 bot-avatar embeds). Verified: `uv lock --check`, clean-room
`uv sync`, `ruff check .` clean, all 6 cogs load, 26 slash commands
synced (native-poll change removed `/tally`), `main.py` without a token
exits with a clear message. Live-verified (2027-01-01): bot logs in as
Synapse#1781, gateway connects; `/wiki` exercised live (drove the
image-object and interaction-expiry fixes); Wikipedia search/page,
lyrics, me_irl, cataas verified against their APIs. Still needs a human
in a guild after a restart: `/help` V2 panel, `/userinfo`, `/poll`,
button games, and Reddit `meme` (needs keys).

## Target
- discord.py **2.7.1**, Python **3.12**, **uv only** (`uv sync`,
  `uv run python main.py` — no pip/venv/requirements.txt).
- **Slash-only for now**: hybrid commands registered as app commands;
  prefix processing disabled (`SynapseBot.process_commands` override),
  no privileged intents requested.
- Dead integrations dropped: Flask keep-alive, DiscordTogether/`startYT`,
  `some-random-api.ml`.

## How to run
```bash
uv sync
cp .env.example .env   # set DISCORD_TOKEN (+ optional keys)
uv run python main.py
```

## Blockers / next step
1. Manual: invoke a few slash commands in a guild where the bot lives
   (`/help`, `/ping`, `/wiki`) to complete the live smoke test.
2. Joke endpoint: official-joke-api.appspot.com returns HTTP 503;
   `/joke` now uses JokeAPI v2 (safe-mode) with the official API as
   fallback, degrading gracefully only if both fail.
3. Prefixes disabled for now (slash-only, no privileged intents); to
   restore them, enable Message Content intent in the Developer Portal,
   set `intents.message_content = True`, and remove the
   `process_commands` override in `bot.py`.
4. Token was rotated on 2026-12-31. Reddit credentials are not
   configured in `.env`; rotate them too if/when added (upstream
   history contains a committed `.env` — `5a47f64`, deleted in
   `bb0bdff`, still in history).

## Working agreement
- **Docs ride along with code:** every PR that changes behavior updates
  the affected files in `docs/` (and `README.md`) in the same PR —
  `CHANGELOG.md` gets an Unreleased entry, `ARCHITECTURE.md` /
  `SYSTEM_DESIGN.md` / `IMPLEMENTATION.md` get design changes,
  `HANDOFF.md` / `TASKS.md` get status changes. No catch-up docs PRs.
- Changes land via PRs to `master` (merge commits, phase history kept).

## Key decisions
- Clone, not fork: `eightvision/synapse-bot` (formerly R.BSOD) is owned by the logged-in
  account, so `gh repo fork` to self is impossible.
- Intermediate commits stay importable: Phase 3 converts all cog
  `setup()`s mechanically; behaviour fixes land per-cog in Phases 4–6.
