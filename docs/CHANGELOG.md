# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### In progress
- Migration to discord.py 2.7.1, uv-managed environment (Python 3.12),
  hybrid prefix (`b/`) + slash commands. Executed phase-by-phase; see
  `TASKS.md`. Each phase is a separate commit on
  `migration/discord-py-2.7-uv`.

## [0.1.0] — upstream R.BSOD baseline (eightvision/R.BSOD, `master`)

Imported 2026-12-31 as phase 0 of the migration. Upstream history:

- 2022-03-06 — Initial commit: "Discord Bot Made In Python" (prefix
  commands, cogs for fun/games/help/info/moderation/owner, Flask
  keep-alive webserver, YouTube Together).
- 2022-11-01, 2023-08-10 — `.env` updates.
- 2025-10-31 — `.env` added, then deleted and replaced with
  `example.env` (2025-11-01); README clarified.
- 2025-11-04 — README typo fix (upstream HEAD `9e3edbd`).
