import discord
from discord.ext import commands

from embeds import BRAND_COLOR, apply_footer

def _is_owner(ctx) -> bool:
    """Owner check from settings (OWNER_IDS env); denies when unset."""
    owner_ids = getattr(getattr(ctx.bot, "settings", None), "owner_ids", frozenset())
    return ctx.author.id in owner_ids


class owner(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(description="Owner only: show the legacy help overview")
    @commands.check(_is_owner)
    async def test(self, ctx):
        embed = discord.Embed(title="Help", description="All commands are listed here", colour=BRAND_COLOR)
        embed.set_author(name="Synapse", icon_url=self.bot.avatar_url)
        embed.set_thumbnail(url=self.bot.avatar_url)
        embed.add_field(
            name="Moderation",
            value="| `kick` | `ban` | `unban` | `mute` | `unmute` | `purge | clear | c` |",
            inline=False,
        )
        embed.add_field(
            name="Fun",
            value="| `emojify` | `meme` | `joke` | `color` | `lyrics` | `wiki` | `cat` |",
            inline=False,
        )
        embed.add_field(name="Information", value="| `whois` |", inline=False)
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed)

    @commands.hybrid_command(aliases=["server"], help="Info about servers Synapse is in")
    @commands.check(_is_owner)
    async def servers(self, ctx):
        """Info about servers Synapse is in"""
        guilds = sorted(self.bot.guilds, key=lambda x: x.member_count or 0, reverse=True)
        await ctx.send("***Top servers with Synapse:***")
        for x in guilds[:5]:
            icon = x.icon.url if x.icon else "no icon"
            await ctx.send(
                f"**{x.name}**, **{x.member_count}** Members, Owned by <@{x.owner_id}>, "
                f"Created at {x.created_at}\n{icon}"
            )
        total = sum(x.member_count or 0 for x in guilds)
        await ctx.send(
            f"**Total number of Synapse users:** ***{total}***!\n"
            f"**Number of servers:** ***{len(guilds)}***!"
        )

    @commands.hybrid_command(description="Show the bot credits")
    async def devs(self, ctx):
        embed = discord.Embed(title="Credits", description="Thanks to all", color=BRAND_COLOR)
        embed.add_field(name="Blue_Screen_of_Death", value="Main Developer", inline=False)
        embed.add_field(name="Manoraj", value="Old Logo designer", inline=False)
        embed.add_field(name="Aditya", value="Api's/Idea", inline=False)
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(owner(bot))
