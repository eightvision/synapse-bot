# Implementation — migration map (discord.py 1.7-era → 2.7.1)

| File | Change |
|---|---|
| `main.py` | Thin entrypoint: build `Settings`, `SynapseBot`, `bot.run(token)`. Removes runtime `pip install` of discord-together, sync webhook, `client.logout()`/`aiosession` restart hack, `client.loop.create_task`. |
| `bot.py` (new) | `commands.Bot` subclass: intents, `setup_hook()` async-loads `cogs.*` and `tree.sync()`s, presence rotation task, `on_ready` logging, global command-error handler. |
| `config.py` (new) | `Settings` dataclass from env; owner IDs parsed from `OWNER_IDS` (was hard-coded `799166480943677470`). |
| `cogs/moderation.py` | Missing `self` on `clear/unban/mute/unmute/ban`; `guild.bans()` → async fetch (`fetch_bans`/paginate semantics in 2.x: `ctx.guild.bans()` is an async iterator — use `async for` or `fetch_ban(user)`); offline-safe role creation; DM `Forbidden` guard; unmute tolerates missing role. |
| `cogs/info.py` | `avatar_url` (removed) → `display_avatar`; `joined_at` may be `None`; `%#d` is Windows-only → `%-d`; empty roles guarded. |
| `cogs/owner.py` | `discord.guilds`/`x.region`/`icon_url_as` (removed) → `bot.guilds`, `voice_region`/dropped region, `icon`; invalid `helpinfo=` kwarg dropped; owner check uses `Settings.owner_ids`. |
| `cogs/game.py` | Originally: `reaction.users().flatten()` (removed) → async iteration; RPS `check` always-truthy bug. Later superseded: `/poll` is a native Discord poll (`/tally` removed), RPS/tic-tac-toe are button views (tic-tac-toe has a bot/human lobby, players-only turns, winner result button). |
| `cogs/help.py` | Ported, then migrated to a Components V2 `LayoutView` panel with category buttons (invoker-only edits) and topic text. |
| `cogs/fun.py` | No import-time env/`praw.Reddit`; sync `requests` → aiohttp or `asyncio.to_thread`; fix double `session.close()` in `lyrics`; undefined `randint`/`current_language` in `wiki`; drop dead `some-random-api.ml` `wasted`; `avatar_url_as` → `display_avatar`. |
| `joke_api.py` | Sync `requests.get` → async aiohttp `get_joke()`. |
| `games/tictactoe.py` | Pure logic unchanged (minimax); the cog's button view drives it (`play_game`'s message loop is no longer used by the command). |
| `embeds.py` (new) | Shared brand system: `BRAND_COLOR`, `apply_footer()` (bot avatar + requester), `link_view()`; all classic embeds restyled to it. |
| `cogs/moderation.py` (`/purge`) | Renamed from `/clear` (`clear`/`c` prefix aliases kept): `amount` required, min 1, `after = now − 14 days` with `bulk=True` (Discord's bulk-delete age limit). |
| `webserver/keep_alive.py` | Deleted (Flask keep-alive); hosting concern, see `SYSTEM_DESIGN.md`. |
| `example.env` → `.env.example` | Renamed vars (`DISCORD_TOKEN` etc.), see `SYSTEM_DESIGN.md`. |
| `cogs/requirements.txt` | Deleted; replaced by `pyproject.toml` + `uv.lock`. |

## Hybrid (prefix + slash) phase — later superseded by slash-only
Convert cog commands to `@commands.hybrid_command` (group: `b/help`
becomes a hybrid command with an optional topic, preserving the
one-screen overview). `tree.sync()` runs in `setup_hook` after
extensions load. Prefix processing was subsequently disabled
(`SynapseBot.process_commands` override, no privileged intents) and
`/help`/`/userinfo` migrated to Components V2; see `CHANGELOG.md`.

## Verification per phase
`uv lock --check`, `uv run ruff check .`,
`uv run python -m compileall .`, and an offline import test that
loads every extension with dummy env values before any live test.
