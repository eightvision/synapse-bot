# Handoff

## Status
**Migration complete on branch `migration/discord-py-2.7-uv`** (Phases
0–8, one gated commit per phase — see `TASKS.md`). Ready to merge after
the manual items below. Verified offline: `uv lock --check`, clean-room
`uv sync`, `ruff check .` clean, all 6 cogs load, 27 commands present as
both prefix and slash, `main.py` without a token exits with a clear
message. Live-verified: Wikipedia search/page. Not live-verified (needs
a real token/guild): actual prefix/slash responses, Reddit `meme`.

## Target
- discord.py **2.7.1**, Python **3.12**, **uv only** (`uv sync`,
  `uv run python main.py` — no pip/venv/requirements.txt).
- **Hybrid** commands: existing `b/` prefix preserved, slash mirrors added.
- Dead integrations dropped: Flask keep-alive, DiscordTogether/`startYT`,
  `some-random-api.ml`.

## How to run
```bash
uv sync
cp .env.example .env   # set DISCORD_TOKEN (+ optional keys)
uv run python main.py
```

## Blockers / next step
1. Merge `migration/discord-py-2.7-uv` → `main` (merge commit keeps the
   phase history; do not squash away the phase commits).
2. Known upstream issue: official-joke-api.appspot.com currently returns
   HTTP 503 — `b/joke` degrades gracefully ("service unavailable") until
   it recovers. Wikipedia search/page verified live against wikipedia-api.
3. Prefixes disabled for now (slash-only, no privileged intents); to
   restore them, enable Message Content intent in the Developer Portal,
   set `intents.message_content = True`, and remove the
   `process_commands` override in `bot.py`.
4. Manual: rotate token/Reddit secret — upstream history contains a
   committed `.env` (`5a47f64`, deleted in `bb0bdff`, still in history).

## Key decisions
- Clone, not fork: `eightvision/synapse-bot` (formerly R.BSOD) is owned by the logged-in
  account, so `gh repo fork` to self is impossible.
- Intermediate commits stay importable: Phase 3 converts all cog
  `setup()`s mechanically; behaviour fixes land per-cog in Phases 4–6.
