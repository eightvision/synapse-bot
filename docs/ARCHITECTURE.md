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
                                        │  intents: guilds, messages, message_content,
                                        │           members (whois), reactions
                                        ├─ setup_hook(): await load_extensions("cogs.*")
                                        │                tree.sync()
                                        ├─ cogs/fun.py        hybrid commands, aiohttp
                                        ├─ cogs/game.py       hybrid commands, reactions
                                        ├─ cogs/help.py       hybrid help
                                        ├─ cogs/info.py       ping / whois(userinfo)
                                        ├─ cogs/moderation.py hybrid, permission checks
                                        ├─ cogs/owner.py      owner-gated, env OWNER_IDs
                                        ├─ games/tictactoe.py unchanged logic
                                        └─ joke_api.py        async aiohttp
```

- **Command model:** hybrid — every command works as `b/<cmd>` prefix
  command and as a Discord slash (app) command.
- **Loading:** async extension loading from `setup_hook()`; each cog
  exposes `async def setup(bot)`.
- **Config:** single `config.Settings` dataclass built from environment
  (`.env` via python-dotenv); no import-time env access.
- **Removed:** Flask keep-alive server, `discord-together`, runtime
  `pip install`, sync `requests.post` startup webhook (replaced by an
  async aiohttp log hook, only when `LOG_WEBHOOK_URL` is set).
