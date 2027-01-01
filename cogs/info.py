import discord
from discord.ext import commands


def _fmt_date(dt) -> str:
    if dt is None:
        return "Unknown"
    return dt.strftime("%a, %-d %B %Y, %I:%M %p UTC")  # %-d: POSIX (was Windows-only %#d)


class info(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(description="Check the bot's latency")
    async def ping(self, ctx):
        await ctx.send(f"🏓 Pong: **{round(self.bot.latency * 1000, 2)}ms**")

    @commands.hybrid_command(aliases=["whois"], description="Show information about a member")
    async def userinfo(self, ctx, member: discord.Member | None = None):
        if member is None:
            member = ctx.author
        embed = discord.Embed(
            colour=discord.Colour.purple(),
            timestamp=ctx.message.created_at,
            title=f"User Info - {member}",
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text=f"Requested by {ctx.author}")
        embed.add_field(name="ID:", value=member.id)
        embed.add_field(name="Display Name:", value=member.display_name)
        embed.add_field(name="Created Account On:", value=_fmt_date(member.created_at))
        embed.add_field(name="Joined Server On:", value=_fmt_date(getattr(member, "joined_at", None)))
        roles = getattr(member, "roles", [])
        embed.add_field(
            name="Roles:",
            value="".join(role.mention for role in roles) or "None",
        )
        top_role = getattr(member, "top_role", None)
        embed.add_field(name="Highest Role:", value=top_role.mention if top_role else "None")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(info(bot))
