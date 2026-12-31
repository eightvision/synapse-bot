import discord
from discord.ext import commands

AVATAR_URL = (
    "https://images-ext-1.discordapp.net/external/s1O1PcLoYLRmTrA7aWd_v5fUyC306aqv6nQIlufJY-Y/"
    "%3Fsize%3D4096/https/cdn.discordapp.com/avatars/860523436224675861/"
    "bf3d9ab1642241ad2022068dc408c62c.webp?width=613&height=613"
)

# topic -> usage text (shown for `/help <topic>` and `/help topic:<topic>`)
TOPICS = {
    "color": "/color hex — or no argument for a random color",
    "poll": '/poll "question" choice1 choice2 ... then `/tally <message-id>`',
    "lyrics": "/lyrics {artist} {song title}",
    "wiki": "/wiki {wikipedia article name}",
    "search": "/search {terms}, then /wiki {a result}",
    "mute": "/mute {@mention} {reason}",
    "unmute": "/unmute @mention",
    "ban": "/ban {@mention} {reason}",
    "kick": "/kick {@mention} {reason}",
    "unban": "/unban {username}",
    "clear": "/clear {amount} (alias: /c)",
    "whois": "/whois {@mention} — defaults to you",
    "qr": "/qr {link or text}",
    "emojify": "/emojify {text}",
    "cat": "/cat — random cat picture",
    "meme": "/meme — random r/memes post (needs Reddit config)",
    "joke": "/joke — random joke",
    "me_irl": "/me_irl — random meme",
    "ping": "/ping — bot latency",
    "tictactoe": "/ttt — play tic-tac-toe (reply `row,col`, or `exit`)",
    "rps": "/rps — rock paper scissors (react to play)",
    "toss": "/flip — flip a coin",
    "tally": "/tally {poll message id}",
}


class help(commands.Cog):
    """Help (the former `/help <command>` group is now one hybrid command)."""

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
            description="For more info type /help {command name} — or use /help with a topic",
            color=discord.Colour.purple(),
        )
        embed.set_author(name="Synapse", icon_url=AVATAR_URL)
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
