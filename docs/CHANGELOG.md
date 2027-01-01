# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed
- Slash-only mode for now: prefix processing disabled
  (`SynapseBot.process_commands` override) and no privileged intents
  requested, so the bot starts without the Developer Portal Message
  Content toggle. Reversible in `bot.py`.
- Embed overhaul: shared Synapse brand system (`embeds.py` — accent
  colour, rich footers with bot avatar, link buttons on wiki/meme
  embeds); `/help` (category buttons) and `/userinfo` migrated to
  Components V2 containers.
- Games modernized: `/poll` is now a native Discord poll (`/tally`
  removed); RPS and tic-tac-toe use buttons. Tic-tac-toe has a
  Play-with-Bot / Play-with-Human lobby ((1/2) → (2/2) join flow,
  players-only turns), a buttons-only 3x3 grid, and a result button
  announcing the winner (winning line highlighted).
- `/clear` renamed to `/purge` (`clear`/`c` kept as prefix aliases):
  `amount` is now required (no default, min 1) and only messages
  younger than 14 days are purged.
- Every slash command now has a real one-line description (previously
  most showed the `…` placeholder).

### Fixed
- `/wiki` crash on wikipedia-api 0.17 image objects, and slow slash
  commands expiring (`Unknown interaction`) — external-fetch commands
  now defer the interaction first.
- `/help` and `/userinfo` crash from an invalid `flags=` kwarg on
  `Context.send()` (LayoutViews set the V2 flag automatically).
- Dead endpoints: `/cat` moved from defunct aws.random.cat to cataas;
  `/joke` moved to JokeAPI v2 (safe-mode) with the official API as
  fallback (it has been returning HTTP 503).

### Manual follow-ups before go-live
- Rotate the Reddit secret if/when configured (token rotated
  2026-12-31; see `HANDOFF.md`); re-enable prefixes only together
  with the Message Content portal toggle.

## [0.2.0] — 2026-12-31

Discord.py 2.7.1 migration, executed phase-by-phase on
`migration/discord-py-2.7-uv` (one gated commit per phase; see `TASKS.md`).

### Added
- uv-managed Python 3.12 environment (`pyproject.toml` + `uv.lock`,
  `ruff`/`pytest` dev group); `.env.example` with renamed variables.
- `config.Settings` + `bot.SynapseBot`: intents, async extension
  loading in `setup_hook`, app-command sync, presence rotation,
  async ready webhook.
- Hybrid commands: every command is available as `b/<cmd>` and `/<cmd>`.
- Docs: architecture, system design, implementation, tasks, handoff.

### Changed
- All cogs ported to discord.py 2.7 APIs (`display_avatar`, async
  ban iteration, async reaction users, `async def setup()`); missing
  `self` parameters and the always-truthy RPS check fixed.
- Fun cog asyncified: aiohttp (cat/lyrics/joke), lazy Reddit via
  `asyncio.to_thread`, `wikipedia-api` for `wiki`/`search`; files
  written to memory (qr/color) instead of disk.
- Owner gating from `OWNER_IDS` env instead of a hard-coded ID.

### Removed
- Flask keep-alive webserver, YouTube Together (`startYT`),
  `wasted` (dead `some-random-api.ml`), runtime `pip install`,
  `cogs/requirements.txt`, subprocess self-restart hack.

## [0.1.0] — upstream baseline (eightvision/synapse-bot, formerly R.BSOD; `master`)

Imported 2026-12-31 as phase 0 of the migration. Upstream history:

- 2022-03-06 — Initial commit: "Discord Bot Made In Python" (prefix
  commands, cogs for fun/games/help/info/moderation/owner, Flask
  keep-alive webserver, YouTube Together).
- 2022-11-01, 2023-08-10 — `.env` updates.
- 2025-10-31 — `.env` added, then deleted and replaced with
  `example.env` (2025-11-01); README clarified.
- 2025-11-04 — README typo fix (upstream HEAD `9e3edbd`).
