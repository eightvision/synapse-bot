import discord
from discord import ui
from discord.ext import commands

from embeds import BRAND_COLOR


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
        """User info as a Components V2 panel."""
        if member is None:
            member = ctx.author
        roles = getattr(member, "roles", [])
        roles_text = " ".join(role.mention for role in roles) or "None"
        if len(roles_text) > 1000:  # TextDisplay limit guard for role-heavy members
            roles_text = roles_text[:1000].rsplit(" ", 1)[0] + f" … (+{len(roles)} roles)"
        top_role = getattr(member, "top_role", None)
        body = (
            f"## {member}\n"
            f"**ID:** {member.id}\n"
            f"**Display Name:** {member.display_name}\n"
            f"**Created Account On:** {_fmt_date(member.created_at)}\n"
            f"**Joined Server On:** {_fmt_date(getattr(member, 'joined_at', None))}\n"
            f"**Roles:** {roles_text}\n"
            f"**Highest Role:** {top_role.mention if top_role else 'None'}\n"
            f"-# Requested by {ctx.author} · Synapse"
        )
        view = ui.LayoutView(timeout=None)
        view.add_item(
            ui.Container(
                ui.Section(
                    ui.TextDisplay(body),
                    accessory=ui.Thumbnail(member.display_avatar.url),
                ),
                accent_colour=BRAND_COLOR,
            )
        )
        # LayoutView auto-sets the components_v2 flag in the payload builder.
        await ctx.send(view=view)


async def setup(bot):
    await bot.add_cog(info(bot))
