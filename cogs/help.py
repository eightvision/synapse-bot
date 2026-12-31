import discord
from discord.ext import commands

AVATAR_URL = (
    "https://images-ext-1.discordapp.net/external/s1O1PcLoYLRmTrA7aWd_v5fUyC306aqv6nQIlufJY-Y/"
    "%3Fsize%3D4096/https/cdn.discordapp.com/avatars/860523436224675861/"
    "bf3d9ab1642241ad2022068dc408c62c.webp?width=613&height=613"
)

# topic -> usage text (shown for `b/help <topic>` and `/help topic:<topic>`)
TOPICS = {
    "color": "b/color hex — or no argument for a random color",
    "poll": 'b/poll "question" choice1 choice2 ... then `b/tally <message-id>`',
    "lyrics": "b/lyrics {artist} {song title}",
    "wiki": "b/wiki {wikipedia article name}",
    "search": "b/search {terms}, then b/wiki {a result}",
    "mute": "b/mute {@mention} {reason}",
    "unmute": "b/unmute @mention",
    "ban": "b/ban {@mention} {reason}",
    "kick": "b/kick {@mention} {reason}",
    "unban": "b/unban {username}",
    "clear": "b/clear {amount} (alias: b/c)",
    "whois": "b/whois {@mention} — defaults to you",
    "qr": "b/qr {link or text}",
    "emojify": "b/emojify {text}",
    "cat": "b/cat — random cat picture",
    "meme": "b/meme — random r/memes post (needs Reddit config)",
    "joke": "b/joke — random joke",
    "me_irl": "b/me_irl — random meme",
    "ping": "b/ping — bot latency",
    "tictactoe": "b/ttt — play tic-tac-toe (reply `row,col`, or `exit`)",
    "rps": "b/rps — rock paper scissors (react to play)",
    "toss": "b/flip — flip a coin",
    "tally": "b/tally {poll message id}",
}


class help(commands.Cog):
    """Help (the former `b/help <command>` group is now one hybrid command)."""

    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="help")
    async def help(self, ctx, topic: str | None = None):
        """Show help, optionally for one command topic."""
        if topic:
            text = TOPICS.get(topic.lower())
            if text is None:
                await ctx.send(
                    f"No help topic `{topic}`. Try one of: {', '.join(sorted(TOPICS))}"
                )
                return
            embed = discord.Embed(color=0x01E477)
            embed.add_field(name=f"How to use {topic.lower()}", value=text, inline=False)
            await ctx.send(embed=embed)
            return

        embed = discord.Embed(
            title="Help",
            description="For more info type b/help {command name} — or use /help with a topic",
            color=discord.Colour.purple(),
        )
        embed.set_author(name="R.BSOD", icon_url=AVATAR_URL)
        embed.set_thumbnail(url=AVATAR_URL)
        embed.add_field(
            name="Moderation",
            value="| `kick` | `ban` | `unban` | `mute` | `unmute` | `clear | c` |",
            inline=False,
        )
        embed.add_field(
            name="Fun",
            value="| `emojify` | `poll`,`tally` | `meme`| `me_irl` | `joke` | `color` | `lyrics` | `wiki ` | `search` | `qr` | `cat` |",
            inline=False,
        )
        embed.add_field(name="Information", value="| `whois` | `ping` |", inline=False)
        embed.add_field(
            name="Games",
            value="| `tictactoe [ttt]` | `rock paper scissor[rps]` | `toss [flip]` |",
            inline=False,
        )
        embed.set_footer(text=f"Requested by {ctx.author}")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(help(bot))
