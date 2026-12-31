# Handoff

## Status
Migration in progress on branch `migration/discord-py-2.7-uv`, executed
phase-by-phase (one gated commit per phase — see `TASKS.md`).
Phases 0–3 done: upstream `eightvision/R.BSOD` cloned into this repo
(`upstream` remote), docs seeded, uv env (Python 3.12, discord.py 2.7.1)
locked and synced — `uv run python -c "import discord"` prints 2.7.1.
Core entrypoint (`config.py`/`bot.py`/thin `main.py`, async extension
loading, intents) landed; offline test loads all 6 cogs (28 prefix
commands). Behaviour fixes per cog follow in Phases 4–6 — notably
`cogs/fun.py` still has legacy logic behind import-safe stubs, and
ruff `F821/F841` is per-file-ignored there until Phase 6.

## Target
- discord.py **2.7.1**, Python **3.12**, **uv only** (`uv sync`,
  `uv run python main.py` — no pip/venv/requirements.txt).
- **Hybrid** commands: existing `b/` prefix preserved, slash mirrors added.
- Dead integrations dropped: Flask keep-alive, DiscordTogether/`startYT`,
  `some-random-api.ml`.

## How to run (once Phase 2+ lands)
```bash
uv sync
cp .env.example .env   # set DISCORD_TOKEN (+ optional keys)
uv run python main.py
```

## Blockers / next step
1. Next: Phase 7 (hybrid slash conversion; redo help as hybrid).
2. Known upstream issue: official-joke-api.appspot.com currently returns
   HTTP 503 — `b/joke` degrades gracefully ("service unavailable") until
   it recovers. Wikipedia search/page verified live against wikipedia-api.
2. Manual: enable Message Content intent in Developer Portal.
3. Manual: rotate token/Reddit secret — upstream history contains a
   committed `.env` (`5a47f64`, deleted in `bb0bdff`, still in history).

## Key decisions
- Clone, not fork: `eightvision/R.BSOD` is owned by the logged-in
  account, so `gh repo fork` to self is impossible.
- Intermediate commits stay importable: Phase 3 converts all cog
  `setup()`s mechanically; behaviour fixes land per-cog in Phases 4–6.
