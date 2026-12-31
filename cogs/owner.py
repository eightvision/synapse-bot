import discord
from discord.ext import commands

AVATAR_URL = (
    "https://images-ext-1.discordapp.net/external/s1O1PcLoYLRmTrA7aWd_v5fUyC306aqv6nQIlufJY-Y/"
    "%3Fsize%3D4096/https/cdn.discordapp.com/avatars/860523436224675861/"
    "bf3d9ab1642241ad2022068dc408c62c.webp?width=613&height=613"
)


def _is_owner(ctx) -> bool:
    """Owner check from settings (OWNER_IDS env); denies when unset."""
    owner_ids = getattr(getattr(ctx.bot, "settings", None), "owner_ids", frozenset())
    return ctx.author.id in owner_ids


class owner(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command()
    @commands.check(_is_owner)
    async def test(self, ctx):
        embed = discord.Embed(title="Help", description="All commands are listed here")
        embed.set_author(name="Synapse", icon_url=AVATAR_URL)
        embed.set_thumbnail(url=AVATAR_URL)
        embed.add_field(
            name="Moderation",
            value="| `kick` | `ban` | `unban` | `mute` | `unmute` | `clear | c` |",
            inline=False,
        )
        embed.add_field(
            name="Fun",
            value="| `emojify` | `meme` | `joke` | `color` | `tweet` |",
            inline=False,
        )
        embed.add_field(name="Information", value="| `whois` |", inline=False)
        embed.set_footer(text=f"Requested by {ctx.author}")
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

    @commands.hybrid_command()
    async def devs(self, ctx):
        embed = discord.Embed(title="Credits", description="Thanks to all", color=0x00FFBF)
        embed.add_field(name="Blue_Screen_of_Death", value="Main Developer", inline=False)
        embed.add_field(name="Manoraj", value="Old Logo designer", inline=False)
        embed.add_field(name="Aditya", value="Api's/Idea", inline=False)
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(owner(bot))
