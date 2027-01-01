# System Design

## Runtime
- Python 3.12, managed exclusively with [uv](https://docs.astral.sh/uv/):
  `uv sync` builds `.venv` from `uv.lock`; run with `uv run python main.py`.
  No `pip`, no manual venv, no `requirements.txt`.
- discord.py 2.7.1 (`commands.Bot` subclass + `app_commands` hybrid).

## Intents
`guilds`, `guild_messages`, `messages`, `guild_reactions` — **no privileged
intents are requested** in the current slash-only mode, so the bot starts
without any Developer Portal toggles. (Re-enabling prefixes would require
additionally enabling the Message Content privileged intent in both
`bot.py` and the Developer Portal.)

## Configuration / secrets
| Variable | Purpose |
|---|---|
| `DISCORD_TOKEN` | Bot token (required) |
| `LOG_WEBHOOK_URL` | Optional startup log webhook |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` | Optional, only for `/meme` |
| `OWNER_IDS` | Comma-separated owner user IDs for owner commands |

Copy `.env.example` to `.env` (git-ignored). **Security note:** upstream
committed a real `.env` in `5a47f64` before deleting it in `bb0bdff`;
the deletion does not erase it from history — the token was rotated
2026-12-31; rotate the Reddit secret too if/when one is configured.

## External integrations
| Service | Used by | Transport |
|---|---|---|
| Reddit (`r/memes`) | `meme` | `praw` via `asyncio.to_thread` (client built lazily) |
| lyrics.ovh | `lyrics` | aiohttp |
| JokeAPI v2 (safe-mode), Official Joke API fallback | `joke` | aiohttp (`joke_api.py`) |
| cataas.com | `cat` | aiohttp |
| Wikipedia | `wiki`, `search` | `wikipedia-api` via `asyncio.to_thread` |

Removed as dead/unmaintainable: `some-random-api.ml` (`wasted`),
Discord YouTube Together (`startYT`), Flask keep-alive server,
`aws.random.cat` (DNS gone; replaced by cataas), and the reaction-based
poll/`tally` (replaced by native Discord polls).

## Failure modes
- Missing optional credentials → affected command replies with a clear
  "not configured" message instead of crashing at import/startup.
- External API errors/timeouts → command-level error message; bot stays up.
- Extension load failure → logged, remaining cogs still load.
- DM failures in moderation (closed DMs) → caught, action still reported.

## Hosting
Any host that can run a long-lived Python process and supply env vars.
No HTTP server is required (keep-alive removed); if the host sleeps
processes, use the platform's own restart/health mechanisms.
