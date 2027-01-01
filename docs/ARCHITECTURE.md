# Architecture

## Current (upstream baseline, formerly R.BSOD)

```
main.py ── sync load_extension() ──► cogs/{fun,game,help,info,moderation,owner}.py
   │                                        │
   ├─ Flask keep_alive thread (webserver/)  ├─ games/tictactoe.py (minimax)
   ├─ DiscordTogether (runtime pip install) ├─ joke_api.py (requests, sync)
   └─ requests webhook on ready             └─ praw / wikipedia (sync, import-time)
```

Flat layout, no package, no config module: env vars read at import time,
owner ID hard-coded, dependencies listed in `cogs/requirements.txt`
(including stdlib `asyncio`/`urllib`).

## Target (this migration)

```
main.py ──► config.Settings (env) ──► bot.SynapseBot(commands.Bot)
                                        │  intents: guilds, messages, reactions
                                        │           (no privileged intents in slash-only mode)
                                        ├─ setup_hook(): await load_extensions("cogs.*")
                                        │                tree.sync()
                                        ├─ cogs/fun.py        slash commands, aiohttp, link buttons
                                        ├─ cogs/game.py       native polls, button RPS/tic-tac-toe
                                        ├─ cogs/help.py       Components V2 help panel + category buttons
                                        ├─ cogs/info.py       ping / whois(userinfo, V2)
                                        ├─ cogs/moderation.py slash moderation (/purge), permission checks
                                        ├─ cogs/owner.py      owner-gated, env OWNER_IDs
                                        ├─ games/tictactoe.py pure logic, driven by button view
                                        ├─ embeds.py          brand colour/footer/link-button helpers
                                        └─ joke_api.py        JokeAPI v2 + official fallback, async
```

- **Command model:** slash-only for now — hybrid commands are registered
  as app commands and prefix processing is disabled
  (`SynapseBot.process_commands` override; reversible in `bot.py`).
- **Presentation:** shared brand system in `embeds.py` (accent colour,
  rich footers, link buttons); `/help` and `/userinfo` use Components V2
  containers; games/polls use buttons and native Discord polls.
- **Loading:** async extension loading from `setup_hook()`; each cog
  exposes `async def setup(bot)`.
- **Config:** single `config.Settings` dataclass built from environment
  (`.env` via python-dotenv); no import-time env access.
- **Removed:** Flask keep-alive server, `discord-together`, runtime
  `pip install`, sync `requests.post` startup webhook (replaced by an
  async aiohttp log hook, only when `LOG_WEBHOOK_URL` is set).
