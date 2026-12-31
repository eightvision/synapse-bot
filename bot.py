"""Bot subclass: intents, async extension loading, presence, ready hook."""

from __future__ import annotations

import logging
import random

import aiohttp
import discord
from discord.ext import commands, tasks

from config import Settings

log = logging.getLogger(__name__)

EXTENSIONS = [
    "cogs.fun",
    "cogs.game",
    "cogs.help",
    "cogs.info",
    "cogs.moderation",
    "cogs.owner",
]


class SynapseBot(commands.Bot):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        intents = discord.Intents.default()
        intents.message_content = True  # privileged: enable in the Developer Portal
        intents.guild_reactions = True
        super().__init__(
            command_prefix=commands.when_mentioned_or("b/"),
            intents=intents,
            help_command=None,  # custom help lives in cogs/help.py
        )

    async def setup_hook(self) -> None:
        for ext in EXTENSIONS:
            try:
                await self.load_extension(ext)
                log.info("loaded %s", ext)
            except Exception:
                log.exception("failed to load %s", ext)
        try:
            synced = await self.tree.sync()
            log.info("synced %d app commands", len(synced))
        except Exception:
            log.exception("failed to sync app commands (are slash commands used yet?)")

    async def on_ready(self) -> None:
        log.info("logged in as %s (id=%s)", self.user, self.user.id if self.user else "?")
        if not self._presence_loop.is_running():
            self._presence_loop.start()
        if self.settings.log_webhook_url:
            await self._post_ready_webhook()

    async def _post_ready_webhook(self) -> None:
        payload = {
            "username": "R.BSOD Logger",
            "embeds": [
                {
                    "title": "BOT IS ONLINE AND READY : cogs loaded successfully!",
                    "description": ":D",
                }
            ],
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.settings.log_webhook_url, json=payload) as resp:
                    resp.raise_for_status()
        except Exception:
            log.exception("ready webhook failed")

    @tasks.loop(seconds=30)
    async def _presence_loop(self) -> None:
        statuses = [f"Playing with {len(self.guilds)} servers", "b/help"]
        await self.change_presence(activity=discord.Game(name=random.choice(statuses)))

    @_presence_loop.before_loop
    async def _before_presence(self) -> None:
        await self.wait_until_ready()
