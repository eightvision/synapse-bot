"""Entrypoint: build settings + bot, run. All logic lives in bot.py/cogs."""

from __future__ import annotations

import logging

import discord

from bot import SynapseBot
from config import Settings


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = Settings.from_env()
    if not settings.token:
        raise SystemExit("DISCORD_TOKEN is not set (copy .env.example to .env)")
    try:
        # log_handler=None: logging is already configured above; discord.py's
        # default handler would duplicate every "discord.*" log line.
        SynapseBot(settings).run(settings.token, log_handler=None)
    except discord.PrivilegedIntentsRequired:
        raise SystemExit(
            "Discord rejected the privileged Message Content intent.\n"
            "Enable it in the Developer Portal: your application -> Bot ->\n"
            "Privileged Gateway Intents -> 'Message Content Intent', then restart.\n"
            "(Resetting the token does not enable this toggle.)"
        ) from None


if __name__ == "__main__":
    main()
