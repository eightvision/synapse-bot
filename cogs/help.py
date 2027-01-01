import discord
from discord import ui
from discord.ext import commands

from embeds import BRAND_COLOR

# topic -> usage text (shown for `/help topic:<topic>`)
TOPICS = {
    "color": "/color hex — or no argument for a random color",
    "poll": '/poll "question" choice1 choice2 ... (native Discord poll; live results in Discord)',
    "lyrics": "/lyrics {artist} {song title}",
    "wiki": "/wiki {wikipedia article name}",
    "search": "/search {terms}, then /wiki {a result}",
    "mute": "/mute {@mention} {reason}",
    "unmute": "/unmute @mention",
    "ban": "/ban {@mention} {reason}",
    "kick": "/kick {@mention} {reason}",
    "unban": "/unban {username}",
    "purge": "/purge {amount} (aliases: /clear, /c)",
    "clear": "/purge {amount} (aliases: /clear, /c)",
    "whois": "/userinfo {@mention} — defaults to you",
    "qr": "/qr {link or text}",
    "emojify": "/emojify {text}",
    "cat": "/cat — random cat picture",
    "meme": "/meme — random r/memes post (needs Reddit config)",
    "joke": "/joke — random joke",
    "me_irl": "/me_irl — random meme",
    "ping": "/ping — bot latency",
    "tictactoe": "/tictactoe — play tic-tac-toe with buttons",
    "rps": "/rps — rock paper scissors (buttons to play)",
    "toss": "/toss — flip a coin",
}

CATEGORIES = {
    "Overview": "Pick a category below, or use `/help <command>` for one command.",
    "Fun": "`emojify` · `poll` · `meme` · `me_irl` · `joke` · `color` · `lyrics` · `wiki` · `search` · `qr` · `cat`",
    "Games": "`tictactoe` · `rps` · `toss` · `poll`",
    "Moderation": "`kick` · `ban` · `unban` · `mute` · `unmute` · `purge` (`clear`, `c`)",
    "Info": "`userinfo` (`whois`) · `ping` · `devs`",
}


def _body(category: str, topic: str | None, author: discord.abc.User) -> str:
    if topic:
        text = TOPICS.get(topic.lower())
        if text is None:
            body = f"## No help topic `{topic}`\nTry one of: {', '.join(sorted(TOPICS))}"
        else:
            body = f"## How to use {topic.lower()}\n{text}"
    else:
        body = f"## {category}\n{CATEGORIES[category]}"
    return f"{body}\n-# Requested by {author} · Synapse"


class HelpView(ui.LayoutView):
    """Components V2 help panel with category buttons."""

    def __init__(self, bot, author: discord.abc.User, category: str = "Overview", topic: str | None = None):
        super().__init__(timeout=180)
        section = ui.Section(
            ui.TextDisplay(f"# Synapse — Help\n{_body(category, topic, author)}"),
            accessory=ui.Thumbnail(bot.avatar_url or None),
        )
        buttons = ui.ActionRow()
        for name in CATEGORIES:
            btn = ui.Button(
                label=name,
                style=discord.ButtonStyle.primary if name == category and not topic else discord.ButtonStyle.secondary,
            )
            btn.callback = self._make_callback(bot, author, name)  # type: ignore[method-assign]
            buttons.add_item(btn)
        self.add_item(
            ui.Container(
                section,
                ui.Separator(),
                buttons,
                accent_colour=BRAND_COLOR,
            )
        )

    def _make_callback(self, bot, author, category):
        async def _callback(interaction: discord.Interaction):
            if interaction.user != author:
                await interaction.response.send_message(
                    "Only the person who ran /help can switch categories.", ephemeral=True
                )
                return
            await interaction.response.edit_message(view=HelpView(bot, author, category=category))

        return _callback


class help(commands.Cog):
    """Help (Components V2 panel with category buttons)."""

    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(
        name="help", description="Show help, optionally for one command topic."
    )
    async def help(self, ctx, topic: str | None = None):
        """Show help, optionally for one command topic."""
        # No flags= kwarg: Context.send() doesn't accept one in 2.7, and a
        # LayoutView makes the payload builder set components_v2 itself.
        await ctx.send(view=HelpView(self.bot, ctx.author, topic=topic))


async def setup(bot):
    await bot.add_cog(help(bot))
