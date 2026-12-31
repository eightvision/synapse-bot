import discord
from discord.ext import commands

class owner(commands.Cog):

  def __init__(self, client):
    self.client = client
  
  def check_if_it_is_me(ctx):
    return ctx.message.author.id == """<enter owner id here>"""
    
  @commands.command()
  @commands.check(check_if_it_is_me)
  async def test(self, ctx):  # phase-3: self required for 2.7 signature; logic ported in phase 4
      embed = discord.Embed(title="Help",
                            description="All commands are listed here")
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
          value="| `emojify` | `meme` | `joke` | `color` | `tweet` |",
          inline=False)
      embed.add_field(name="Information", value="| `whois` |", inline=False)
      embed.set_footer(text=f"Requested by {ctx.author}")
      await ctx.send(embed=embed)

  @commands.command(helpinfo='Info about servers R.BSOD is in', aliases=['server'])
  @commands.check(check_if_it_is_me)
  async def servers(self, ctx):
    '''
    Info about servers R.BSOD is in
    '''
    servers = discord.guilds
    servers.sort(key=lambda x: x.member_count, reverse=True)
    await ctx.send('***Top servers with R.BSOD:***')
    for x in servers[:5]:
        await ctx.send(
            '**{}**, **{}** Members, {} region, Owned by <@{}>, Created at {}\n{}'
            .format(x.name, x.member_count, x.region, x.owner_id, x.created_at,
                    x.icon_url_as(format='png', size=32)))
    y = 0
    for x in discord.guilds:
        y += x.member_count
    await ctx.send(
        '**Total number of R.BSOD users:** ***{}***!\n**Number of servers:** ***{}***!'
        .format(y, len(discord.guilds)))
  
  @commands.command()
  async def devs(self, ctx):
    embed = discord.Embed(title="Credits",
                          description="Thanks to all",
                          color=0x00ffbf)
    embed.add_field(name="Blue_Screen_of_Death",
                    value="Main Developer",
                    inline=False)
    embed.add_field(name="Manoraj", value="Old Logo designer", inline=False)
    embed.add_field(name="Aditya", value="Api's/Idea", inline=False)
    await ctx.send(embed=embed)

async def setup(client):
  await client.add_cog(owner(client))
