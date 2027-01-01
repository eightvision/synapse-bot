import datetime
import random

import discord
from discord import ui
from discord.ext import commands

from games import tictactoe


def _rps_result(player: str, bot: str) -> str:
    """Return 'tie', 'player', or 'bot' for 🌑(rock)/📄(paper)/✂(scissors)."""
    if player == bot:
        return "tie"
    beats = {"🌑": "✂", "📄": "🌑", "✂": "📄"}
    return "player" if beats[player] == bot else "bot"


class RPSView(ui.View):
    def __init__(self, author: discord.abc.User):
        super().__init__(timeout=20)
        self.author = author
        self.bot_choice = random.choice(["🌑", "📄", "✂"])
        for emoji in ["🌑", "📄", "✂"]:
            btn = ui.Button(label=emoji, custom_id=emoji)
            btn.callback = self._make_callback(emoji)  # type: ignore[method-assign]
            self.add_item(btn)

    def _make_callback(self, emoji: str):
        async def _callback(interaction: discord.Interaction):
            if interaction.user != self.author:
                await interaction.response.send_message(
                    "This game isn't for you — run /rps yourself!", ephemeral=True
                )
                return
            outcome = _rps_result(emoji, self.bot_choice)
            verdict = {
                "tie": "**It's a Tie :ribbon:**",
                "player": "**You win :sparkles:**",
                "bot": "**I win :robot:**",
            }[outcome]
            for child in self.children:
                child.disabled = True
            await interaction.response.edit_message(
                content=f"**:man_in_tuxedo_tone1:\t{emoji}\n:robot:\t{self.bot_choice}**\n{verdict}",
                view=self,
            )
            self.stop()

        return _callback


_BOARD_EMOJI = {":x:": "❌", ":o:": "⭕", None: "·"}


class TicTacToeView(ui.View):
    """Button-board tic-tac-toe reusing games.tictactoe pure logic."""

    def __init__(self, author: discord.abc.User, chance_for_error: float = 0.2):
        super().__init__(timeout=180)
        self.author = author
        self.chance_for_error = chance_for_error
        self.board = tictactoe.EMPTY_BOARD
        self.winner: str | None = None
        self.buttons: list[ui.Button] = []
        for idx in range(9):
            btn = ui.Button(label=_BOARD_EMOJI[None], custom_id=f"ttt-{idx}", row=idx // 3)
            btn.callback = self._make_callback(idx)  # type: ignore[method-assign]
            self.add_item(btn)
            self.buttons.append(btn)

    def _sync_buttons(self):
        for idx, btn in enumerate(self.buttons):
            btn.label = _BOARD_EMOJI[self.board[idx]]
            btn.disabled = self.board[idx] is not None or self.winner is not None

    def _make_callback(self, idx: int):
        async def _callback(interaction: discord.Interaction):
            if interaction.user != self.author:
                await interaction.response.send_message(
                    "This game isn't for you — run /tictactoe yourself!", ephemeral=True
                )
                return
            if self.board[idx] is not None or self.winner is not None:
                return
            col, row = tictactoe.index_to_col_row(idx)
            try:
                self.board, self.winner = tictactoe.play(self.board, ":x:", col, row)
            except tictactoe.IllegalMove:
                return
            if self.winner is None:
                if random.random() < self.chance_for_error:
                    self.board, self.winner = tictactoe.play_random_move(self.board, ":o:")
                else:
                    self.board, self.winner = tictactoe.play_best_move(self.board, ":o:")
            self._sync_buttons()
            footer = ""
            if self.winner == "T":
                footer = "\n**It's a Tie! :ribbon:**"
            elif self.winner == ":o:":
                footer = "\n**I am the winner! :robot:**"
            elif self.winner == ":x:":
                footer = "\n**You are the winner! :trophy:**"
            await interaction.response.edit_message(
                content=f"{tictactoe.get_printable_board(self.board)}{footer}",
                view=self,
            )
            if self.winner is not None:
                self.stop()

        return _callback

    async def on_timeout(self):
        for btn in self.buttons:
            btn.disabled = True


class Game(commands.Cog):
    """Play various Games"""

    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(
        name="tictactoe",
        aliases=["ttt"],
        description="Play Tic-Tac-Toe against the bot (button board)",
    )
    async def ttt(self, ctx):
        """Play Tic-Tac-Toe"""
        await ctx.send(
            content=f"{ctx.author.mention} — your move, ❌\n{tictactoe.get_printable_board(tictactoe.EMPTY_BOARD)}",
            view=TicTacToeView(ctx.author),
        )

    @commands.hybrid_command(
        name="toss", aliases=["flip"], description="Flip a coin"
    )
    async def toss(self, ctx):
        """Flips a Coin"""
        coin = ["+ heads", "- tails"]
        await ctx.send(f"```diff\n{random.choice(coin)}\n```")

    @commands.hybrid_command(
        name="poll",
        description="Create a native Discord poll (question plus choices)",
    )
    async def quickpoll(self, ctx, question: str, *, options: str, duration_hours: int = 24):
        """Create a native Discord poll (badges/tally handled by Discord itself)"""
        choices = tuple(options.split())
        if len(choices) <= 1:
            await ctx.send("You need more than one option to make a poll!")
            return
        if len(choices) > 10:
            await ctx.send("You cannot make a poll for more than 10 things!")
            return
        if not 1 <= duration_hours <= 768:
            await ctx.send("Poll duration must be between 1 and 768 hours (32 days).")
            return

        if len(choices) == 2 and {c.lower() for c in choices} == {"yes", "no"}:
            emojis = ["✅", "❌"]
        else:
            emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

        poll = discord.Poll(
            question=question,
            duration=datetime.timedelta(hours=duration_hours),
        )
        for choice, emoji in zip(choices, emojis, strict=True):
            poll.add_answer(text=choice, emoji=emoji)
        await ctx.send(poll=poll)

    @commands.hybrid_command(
        name="rps",
        aliases=["rockpaperscissors"],
        description="Play Rock, Paper, Scissors with buttons",
    )
    async def rps(self, ctx):
        """Play Rock, Paper, Scissors"""
        await ctx.send(
            content="**Rock Paper Scissors**\nChoose your shape:",
            view=RPSView(ctx.author),
        )


async def setup(bot):
    await bot.add_cog(Game(bot))
