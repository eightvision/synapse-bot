import discord
from discord.ext import commands

class help(commands.Cog):

  def __init__(self, client):
    self.client = client


  @commands.group(invoke_without_command=True)
  async def help(self, ctx):
    embed = discord.Embed(
        title="Help",
        description="For more info type b/help {command name}",
        color=discord.Colour.purple())
    embed.set_author(
        name="R.BSOD",
        icon_url=
        "https://images-ext-1.discordapp.net/external/s1O1PcLoYLRmTrA7aWd_v5fUyC306aqv6nQIlufJY-Y/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/860523436224675861/bf3d9ab1642241ad2022068dc408c62c.webp?width=613&height=613"
    )
    embed.set_thumbnail(
        url=
        "https://images-ext-1.discordapp.net/external/s1O1PcLoYLRmTrA7aWd_v5fUyC306aqv6nQIlufJY-Y/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/860523436224675861/bf3d9ab1642241ad2022068dc408c62c.webp?width=613&height=613"
    )
    embed.add_field(
        name="Moderation",
        value="| `kick` | `ban` | `unban` | `mute` | `unmute` | `clear | c` |",
        inline=False)
    embed.add_field(
        name="Fun",
        value=
        "| `emojify` | `poll`,`tally` | `meme`| `me_irl` | `joke` | `color` | `wasted` | `lyrics` | `startYT` | `wiki ` | `search` | `qr` | `cat` |",
        inline=False)
    embed.add_field(name="Information",
                    value="| `whois` | `ping` |",
                    inline=False)
    embed.add_field(name="Games",
                    value="| `ticatactoe [ttt]` | `rock paper scissor[rps]` |",
                    inline=False)
    embed.set_footer(text=f"Requested by {ctx.author}")
    await ctx.send(embed=embed)


  @help.command()
  async def startYT(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use startYT",
                      value="Join a vc then type the command",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def color(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use color command",
                      value="b/color hex or rgb value or any image",
                      inline=False)
      await ctx.send(embed=embed)

  @help.command()
  async def poll(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use poll command",
                      value='b/poll "question" choices if cjoices has yes no then out would be different try out yourself ;) \n then use b/tally {poll id or message id} to calculate it!',
                      inline=False)
      await ctx.send(embed=embed)

  @help.command()
  async def wasted(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use wasted command",
                      value="b/wasted {@mention}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def tweet(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use tweet command",
                      value="b/tweet {name} {message}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def lyrics(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use lyrics command",
                      value="b/lyrics {author} {name of song}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def wiki(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use wiki command",
                      value="b/wiki {wikipedia name}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def search(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(
          name="How to use search command",
          value=
          "b/search {wiki} and then b/wiki {paste any result from b/search}",
          inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def mute(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(
          name="How to use mute command",
          value="b/mute {@mention} {reason if no reason given reason = none}",
          inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def unmute(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use unmute command",
                      value="b/unmute @mention",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def ban(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(
          name="How to use ban command",
          value="b/ban {@mention} {reason if no reason given reason = none}",
          inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def kick(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(
          name="How to use kick command",
          value="b/kick {@mention} {reason if no reason given reason = none}",
          inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def unban(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use unban command",
                      value="b/unban {@mention}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def clear(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use clear command",
                      value="b/c or b/clear {amount}",
                      inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def whois(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(
          name="How to use whois command",
          value="b/whois {@mention} if no mention it will show your info",
          inline=False)
      await ctx.send(embed=embed)


  @help.command()
  async def qr(self, ctx):
      embed = discord.Embed(color=0x01e477)
      embed.add_field(name="How to use qr command",
                      value="b/qr {link or text}",
                      inline=False)
      await ctx.send(embed=embed)

async def setup(client):
  await client.add_cog(help(client))