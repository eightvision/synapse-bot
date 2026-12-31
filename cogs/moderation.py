import discord
from discord.ext import commands

class moderation(commands.Cog):

  def __init__(self, client):
    self.client = client
  
  @commands.command(aliases=['c'])
  @commands.has_permissions(manage_messages=True)
  async def clear(ctx, amount=2):
    await ctx.channel.purge(limit=amount)

  @commands.command()
  @commands.has_permissions(ban_members=True)
  async def unban(ctx, *, username: str):
    try:
        banlist = await ctx.guild.bans()
    except discord.errors.Forbidden:
        await ctx.send("You don't have ban perms!")
        return
    user = None
    for ban in banlist:
        if ban.user.name == username:
            user = ban.user
    if user is None:
        await ctx.reply("User Not found")
        return
    await ctx.guild.unban(user)
    await ctx.send(f"Unbanned! {username}")

  @commands.command(description="Mutes the specified user.")
  @commands.has_permissions(manage_messages=True)
  async def mute(ctx, member: discord.Member, *, reason=None):
    guild = ctx.guild
    mutedRole = discord.utils.get(guild.roles, name="Muted")

    if not mutedRole:
        mutedRole = await guild.create_role(name="Muted")

        for channel in guild.channels:
            await channel.set_permissions(mutedRole,
                                          speak=False,
                                          send_messages=False,
                                          read_message_history=True,
                                          read_messages=False)
    embed = discord.Embed(title="muted",
                          description=f"{member.mention} was muted ",
                          colour=discord.Colour.light_gray())
    embed.add_field(name="reason:", value=reason, inline=False)
    await ctx.send(embed=embed)
    await member.add_roles(mutedRole, reason=reason)
    await member.send(
        f" you have been muted from: {guild.name} reason: {reason}")


  @commands.command(description="Unmutes a specified user.")
  @commands.has_permissions(manage_messages=True)
  async def unmute(ctx, member: discord.Member):
    mutedRole = discord.utils.get(ctx.guild.roles, name="Muted")

    await member.remove_roles(mutedRole)
    await member.send(f" you have unmuted from: - {ctx.guild.name}")
    embed = discord.Embed(title="unmute",
                          description=f" unmuted-{member.mention}",
                          colour=discord.Colour.light_gray())
    await ctx.send(embed=embed)


  @commands.command()
  @commands.has_permissions(ban_members=True)
  async def ban(ctx, member: discord.Member, *, reason=None):
      await member.ban(reason=reason)
      await ctx.send(f'User {member} has been banned by {ctx.author}')


  @commands.command()
  @commands.has_permissions(kick_members=True)
  async def kick(self, ctx, member: discord.Member, *, reason=None):
      await member.kick(reason=reason)
      await ctx.send(f'User {member} has been kicked by {ctx.author}')


async def setup(client):
  await client.add_cog(moderation(client))