"""Entrypoint: build settings + bot, run. All logic lives in bot.py/cogs."""

from __future__ import annotations

import logging

from bot import SynapseBot
from config import Settings


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = Settings.from_env()
    if not settings.token:
        raise SystemExit("DISCORD_TOKEN is not set (copy .env.example to .env)")
    SynapseBot(settings).run(settings.token)


if __name__ == "__main__":
    main()
