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
    """Buttons-only tic-tac-toe: lobby first, then a 3x3 button grid.

    Lobby: [Play with Bot] [Play with Human]. A human click updates the
    human button to "(1/2)"; a second, different human clicking starts the
    game "(2/2)" with only those two players allowed to move (X = first
    clicker). In bot mode the clicker plays X against the bot's O.
    No text board is sent — the buttons themselves are the board.
    """

    def __init__(self, author: discord.abc.User, chance_for_error: float = 0.2):
        super().__init__(timeout=180)
        self.author = author
        self.chance_for_error = chance_for_error
        self.board = tictactoe.EMPTY_BOARD
        self.winner: str | None = None
        self.turn = ":x:"
        self.players: dict[str, discord.abc.User | None] = {":x:": None, ":o:": None}
        self.mode: str | None = None  # None (lobby) | "waiting" | "bot" | "pvp"
        self.buttons: list[ui.Button] = []

        self.bot_button = ui.Button(
            label="🤖 Play with Bot", style=discord.ButtonStyle.primary, custom_id="ttt-bot"
        )
        self.bot_button.callback = self._lobby_bot_callback  # type: ignore[method-assign]
        self.human_button = ui.Button(
            label="👥 Play with Human", style=discord.ButtonStyle.secondary, custom_id="ttt-human"
        )
        self.human_button.callback = self._lobby_human_callback  # type: ignore[method-assign]
        self.add_item(self.bot_button)
        self.add_item(self.human_button)

    # -- lobby -----------------------------------------------------------
    async def _lobby_bot_callback(self, interaction: discord.Interaction):
        self._start_game(interaction, mode="bot", x_player=interaction.user, o_player=None)
        await interaction.response.edit_message(view=self)

    async def _lobby_human_callback(self, interaction: discord.Interaction):
        if self.mode == "waiting":
            if interaction.user == self.players[":x:"]:
                await interaction.response.send_message(
                    "Waiting for another player to join (1/2)…", ephemeral=True
                )
                return
            # Second human joins -> game starts, only these two may play.
            self.human_button.label = "👥 Play with Human (2/2)"
            self._start_game(
                interaction, mode="pvp", x_player=self.players[":x:"], o_player=interaction.user
            )
            await interaction.response.edit_message(view=self)
            return
        # First human: take the X seat and wait for an opponent.
        self.mode = "waiting"
        self.players[":x:"] = interaction.user
        self.human_button.label = "👥 Play with Human (1/2)"
        self.bot_button.disabled = True
        await interaction.response.edit_message(view=self)

    def _start_game(self, interaction, *, mode, x_player, o_player):
        self.mode = mode
        self.players = {":x:": x_player, ":o:": o_player}
        self.turn = ":x:"
        self.clear_items()
        self.buttons = []
        for idx in range(9):
            btn = ui.Button(
                label=_BOARD_EMOJI[None],
                custom_id=f"ttt-{idx}",
                row=idx // 3,
                style=discord.ButtonStyle.secondary,
            )
            btn.callback = self._make_callback(idx)  # type: ignore[method-assign]
            self.add_item(btn)
            self.buttons.append(btn)

    # -- board -----------------------------------------------------------
    def _winning_line(self) -> tuple[int, int, int] | None:
        lines = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
        for line in lines:
            if self.winner in (":x:", ":o:") and all(self.board[i] == self.winner for i in line):
                return line
        return None

    def _add_result_button(self):
        """Show who won (or the draw) as a disabled button under the grid,
        and highlight the winning line."""
        if any(getattr(c, "custom_id", None) == "ttt-result" for c in self.children):
            return
        if self.winner == "T":
            label, style = "🤝 It's a tie!", discord.ButtonStyle.secondary
        elif self.winner == ":o:" and self.mode == "bot":
            label, style = "🏆 Synapse wins!", discord.ButtonStyle.success
        else:
            winner = self.players.get(self.winner)  # type: ignore[arg-type]
            name = getattr(winner, "display_name", None) or (str(winner) if winner else "?")
            label, style = f"🏆 {name} wins!", discord.ButtonStyle.primary
        self.add_item(
            ui.Button(label=label, custom_id="ttt-result", row=3, disabled=True, style=style)
        )

    def _sync_buttons(self):
        styles = {
            ":x:": discord.ButtonStyle.danger,
            ":o:": discord.ButtonStyle.success,
            None: discord.ButtonStyle.secondary,
        }
        winning = set(self._winning_line() or ())
        for idx, btn in enumerate(self.buttons):
            btn.label = _BOARD_EMOJI[self.board[idx]]
            btn.style = (
                discord.ButtonStyle.primary if idx in winning else styles[self.board[idx]]
            )
            btn.disabled = self.board[idx] is not None or self.winner is not None

    def _expected_player(self):
        if self.mode == "bot":
            return self.players[":x:"] if self.turn == ":x:" else None
        return self.players[self.turn]

    def _make_callback(self, idx: int):
        async def _callback(interaction: discord.Interaction):
            if self.winner is not None or self.board[idx] is not None:
                return
            if interaction.user != self._expected_player():
                await interaction.response.send_message(
                    "Only the two players can move, and only on their turn.", ephemeral=True
                )
                return
            col, row = tictactoe.index_to_col_row(idx)
            try:
                self.board, self.winner = tictactoe.play(self.board, self.turn, col, row)
            except tictactoe.IllegalMove:
                return
            if self.mode == "bot" and self.winner is None:
                if random.random() < self.chance_for_error:
                    self.board, self.winner = tictactoe.play_random_move(self.board, ":o:")
                else:
                    self.board, self.winner = tictactoe.play_best_move(self.board, ":o:")
                self.turn = ":x:"
            elif self.mode == "pvp" and self.winner is None:
                self.turn = ":o:" if self.turn == ":x:" else ":x:"
            if self.winner is not None:
                self._add_result_button()
            self._sync_buttons()
            await interaction.response.edit_message(view=self)
            if self.winner is not None:
                self.stop()

        return _callback

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True  # type: ignore[attr-defined]


class Game(commands.Cog):
    """Play various Games"""

    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(
        name="tictactoe",
        aliases=["ttt"],
        description="Tic-Tac-Toe: play with the bot or a friend (button board)",
    )
    async def ttt(self, ctx):
        """Play Tic-Tac-Toe"""
        await ctx.send(view=TicTacToeView(ctx.author))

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
