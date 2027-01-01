"""Entrypoint: build settings + bot, run. All logic lives in bot.py/cogs."""

from __future__ import annotations

import logging

import discord

from bot import SynapseBot
from config import Settings


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    # Keep per-request HTTP/Wikipedia chatter out of the bot log.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("wikipediaapi").setLevel(logging.WARNING)
    settings = Settings.from_env()
    if not settings.token:
        raise SystemExit("DISCORD_TOKEN is not set (copy .env.example to .env)")
    try:
        # log_handler=None: logging is already configured above; discord.py's
        # default handler would duplicate every "discord.*" log line.
        SynapseBot(settings).run(settings.token, log_handler=None)
    except discord.PrivilegedIntentsRequired:
        raise SystemExit(
            "Discord rejected a requested privileged gateway intent.\n"
            "The bot currently requests none, so check the Developer Portal\n"
            "application settings, or re-enable in code only with the\n"
            "corresponding portal toggle enabled."
        ) from None


if __name__ == "__main__":
    main()
