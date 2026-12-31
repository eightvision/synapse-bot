# Tasks — phase-by-phase migration

Branch `migration/discord-py-2.7-uv`. One commit per phase, each gated
before commit. `git revert <phase-commit>` rolls back a single phase.

- [x] **Phase 0 — baseline:** clone `eightvision/synapse-bot` (formerly R.BSOD), `origin`→`upstream`,
      `.gitignore`, branch created.
- [x] **Phase 1 — docs:** this file + `CHANGELOG/ARCHITECTURE/SYSTEM_DESIGN/
      IMPLEMENTATION/HANDOFF.md` seeded.
- [x] **Phase 2 — uv env:** `pyproject.toml` (Python 3.12, discord.py 2.7.1),
      `uv.lock`, `.python-version`, `.env.example`; delete
      `cogs/requirements.txt`. Gate: `uv lock --check && uv sync`.
- [x] **Phase 3 — core entrypoint:** `config.py` + `bot.py` + thin `main.py`,
      async `setup_hook` extension loading, intents, presence task; mechanical
      `async def setup()` conversion in all cogs; delete `webserver/`.
      Gate: ruff + compileall + offline extension-load test.
- [x] **Phase 4 — simple cogs:** moderation/info/owner fixes (see
      `IMPLEMENTATION.md`). Gate: imports + `b/ping`, `b/whois` smoke test.
- [x] **Phase 5 — game/help:** reaction iteration, RPS check fix, tictactoe
      verified. Gate: `b/ttt`, `b/rps`, `b/poll`/`b/tally`, `b/help`.
- [x] **Phase 6 — fun:** async HTTP, lazy Reddit, dead APIs dropped, async
      `joke_api`. Gate: `b/meme`, `b/joke`, `b/lyrics`, `b/cat`, `b/wiki`.
- [x] **Phase 7 — hybrid slash:** `hybrid_command` conversion, `tree.sync()`.
      Gate: slash mirrors respond in a test guild.
- [x] **Phase 8 — release docs:** README rewrite, changelog versioned,
      HANDOFF finalized, clean-room `uv sync` verification.

## Manual blockers (outside code)
- [ ] Enable **Message Content** privileged intent in the Developer Portal.
- [ ] Rotate `DISCORD_TOKEN` / Reddit credentials (`.env` exists in upstream
      git history despite later deletion).
- [ ] Create a test guild + provide a real token for live smoke tests.
