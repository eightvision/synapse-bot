"""Shared Synapse embed branding: one accent colour, rich standard footer,
and link-button helper used across cogs."""

import datetime

import discord
from discord import ui

BRAND_COLOR = discord.Colour(0x7C6CF8)


def apply_footer(
    embed: discord.Embed,
    bot: discord.Client,
    author: discord.abc.User,
    *,
    timestamp: datetime.datetime | None = None,
) -> discord.Embed:
    """Standard Synapse footer: bot avatar + requester, optional timestamp."""
    embed.set_footer(text=f"Requested by {author}", icon_url=bot.avatar_url)
    if timestamp is not None:
        embed.timestamp = timestamp
    return embed


def link_view(url: str, label: str = "Open link") -> ui.View:
    """A view holding a single link button (opens in the user's browser)."""
    view = ui.View(timeout=None)
    view.add_item(ui.Button(label=label, url=url, style=discord.ButtonStyle.link))
    return view
