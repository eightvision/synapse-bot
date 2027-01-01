import datetime

import discord
from discord.ext import commands

from embeds import BRAND_COLOR, apply_footer


class moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(
        name="purge",
        aliases=["clear", "c"],
        description="Delete up to N messages from the last 14 days",
    )
    @commands.has_permissions(manage_messages=True)
    async def purge(self, ctx, amount: int):
        if amount < 1:
            await ctx.send("Amount must be at least 1.")
            return
        # Only messages younger than 14 days can be bulk-deleted by Discord.
        after = discord.utils.utcnow() - datetime.timedelta(days=14)
        await ctx.channel.purge(limit=amount, after=after, bulk=True)

    @commands.hybrid_command(description="Unban a user by username")
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, *, username: str):
        user = None
        try:
            async for ban in ctx.guild.bans():
                if ban.user.name == username:
                    user = ban.user
                    break
        except discord.errors.Forbidden:
            await ctx.send("You don't have ban perms!")
            return
        if user is None:
            await ctx.reply("User Not found")
            return
        await ctx.guild.unban(user)
        await ctx.send(f"Unbanned! {username}")

    @commands.hybrid_command(description="Mutes the specified user.")
    @commands.has_permissions(manage_messages=True)
    async def mute(self, ctx, member: discord.Member, *, reason: str | None = None):
        guild = ctx.guild
        muted_role = discord.utils.get(guild.roles, name="Muted")
        if not muted_role:
            muted_role = await guild.create_role(name="Muted")
            for channel in guild.channels:
                try:
                    await channel.set_permissions(
                        muted_role,
                        speak=False,
                        send_messages=False,
                        read_message_history=True,
                        read_messages=False,
                    )
                except (discord.errors.Forbidden, discord.errors.InvalidData):
                    continue
        embed = discord.Embed(
            title="muted",
            description=f"{member.mention} was muted ",
            colour=BRAND_COLOR,
        )
        embed.add_field(name="reason:", value=reason or "None", inline=False)
        apply_footer(embed, self.bot, ctx.author, timestamp=discord.utils.utcnow())
        await ctx.send(embed=embed)
        await member.add_roles(muted_role, reason=reason)
        try:
            await member.send(f" you have been muted from: {guild.name} reason: {reason}")
        except discord.errors.HTTPException:
            pass  # closed DMs must not fail the moderation action

    @commands.hybrid_command(description="Unmutes a specified user.")
    @commands.has_permissions(manage_messages=True)
    async def unmute(self, ctx, member: discord.Member):
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if muted_role is None:
            await ctx.send("There is no Muted role in this server.")
            return
        await member.remove_roles(muted_role)
        try:
            await member.send(f" you have unmuted from: - {ctx.guild.name}")
        except discord.errors.HTTPException:
            pass
        embed = discord.Embed(
            title="unmute",
            description=f" unmuted-{member.mention}",
            colour=BRAND_COLOR,
        )
        apply_footer(embed, self.bot, ctx.author, timestamp=discord.utils.utcnow())
        await ctx.send(embed=embed)

    @commands.hybrid_command(description="Ban a member, with an optional reason")
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason: str | None = None):
        await member.ban(reason=reason)
        await ctx.send(f"User {member} has been banned by {ctx.author}")

    @commands.hybrid_command(description="Kick a member, with an optional reason")
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason: str | None = None):
        await member.kick(reason=reason)
        await ctx.send(f"User {member} has been kicked by {ctx.author}")


async def setup(bot):
    await bot.add_cog(moderation(bot))
