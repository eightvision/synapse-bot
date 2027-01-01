import asyncio
import io
import random
import re
from urllib.parse import quote

import aiohttp
import discord
import praw
import qrcode
import wikipediaapi
from discord.ext import commands
from PIL import Image

import joke_api
from embeds import BRAND_COLOR, apply_footer, link_view

WIKI_LOGO = "https://www.wikipedia.org/static/images/project-logos/enwiki.png"


async def _get_json(url: str):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        async with session.get(url) as response:
            response.raise_for_status()
            return await response.json()


def _wiki():
    return wikipediaapi.Wikipedia(language="en", user_agent="Synapse (synapse-bot)")


class fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._reddit = None

    def _get_reddit(self):
        if self._reddit is None:
            settings = self.bot.settings
            if not settings.reddit_client_id or not settings.reddit_client_secret:
                return None
            self._reddit = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent="Synapse",
            )
        return self._reddit

    async def _send_api_error(self, ctx):
        await ctx.send("Sorry, that service is unavailable right now. Please try again later.")

    async def _defer(self, ctx):
        """Acknowledge slow slash invocations within Discord's 3s window.

        Without this, commands that fetch from external APIs (wiki, meme,
        lyrics, ...) fail with 'Unknown interaction' (error 10062).
        """
        if ctx.interaction is not None and not ctx.interaction.response.is_done():
            await ctx.defer()

    @commands.hybrid_command(description="Show a random cat picture")
    async def cat(self, ctx):
        await self._defer(ctx)
        try:
            # aws.random.cat no longer resolves; cataas returns {url: absolute image URL}
            data = await _get_json("https://cataas.com/cat?json=true")
        except Exception:
            await self._send_api_error(ctx)
            return
        url = data.get("url", "")
        if url.startswith("/"):
            url = "https://cataas.com" + url
        embed = discord.Embed(title="Kitty Cat 🐈", description="Cats :star_struck:", colour=BRAND_COLOR)
        embed.set_image(url=url)
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed)

    # `wasted` dropped: it depended on the dead some-random-api.ml service.

    def _fetch_meme(self) -> tuple[str, str] | None:
        """Return (image_url, reddit permalink URL) or None."""
        reddit = self._get_reddit()
        if reddit is None:
            return None
        posts = [p for p in reddit.subreddit("memes").hot(limit=15) if not p.stickied]
        if not posts:
            return None
        post = random.choice(posts)
        return post.url, f"https://www.reddit.com{post.permalink}"

    @commands.hybrid_command(description="Show a random meme from r/memes")
    async def meme(self, ctx):
        settings = self.bot.settings
        if not settings.reddit_client_id or not settings.reddit_client_secret:
            await ctx.send("Reddit is not configured (REDDIT_CLIENT_ID/SECRET unset).")
            return
        await self._defer(ctx)
        try:
            fetched = await asyncio.to_thread(self._fetch_meme)
        except Exception:
            await self._send_api_error(ctx)
            return
        if not fetched:
            await self._send_api_error(ctx)
            return
        url, permalink = fetched
        embed = discord.Embed(title="MEME!", description="xD", colour=BRAND_COLOR)
        embed.set_image(url=url)
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed, view=link_view(permalink, "Original post"))

    @commands.hybrid_command(description="Tell a random joke")
    async def joke(self, ctx):
        await self._defer(ctx)
        data = await joke_api.get_joke()
        if not data:
            await self._send_api_error(ctx)
            return
        await ctx.send(data["setup"] + "\n" + data["punchline"])

    @commands.hybrid_command(description="Show the lyrics for a song")
    async def lyrics(self, ctx, artist: str, *, title: str):
        await self._defer(ctx)
        url = f"https://api.lyrics.ovh/v1/{quote(artist)}/{quote(title)}"
        try:
            data = await _get_json(url)
        except Exception:
            await ctx.send("Song not found! Please enter a correct artist and song title")
            return
        lyrics = data.get("lyrics")
        if not lyrics:
            await ctx.send("Song not found! Please enter a correct artist and song title")
            return
        if len(lyrics) > 2048:
            lyrics = lyrics[:2048]
        embed = discord.Embed(title=title, description=lyrics, color=BRAND_COLOR)
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed)

    @commands.hybrid_command(description="Search Wikipedia article titles")
    async def search(self, ctx, *, message: str):
        await self._defer(ctx)

        def _search():
            results = _wiki().search(message, limit=5)
            pages = getattr(results, "pages", results)  # SearchResults wrapper in wikipedia-api>=0.6
            return list(pages.keys())

        try:
            titles = await asyncio.to_thread(_search)
        except Exception:
            await self._send_api_error(ctx)
            return
        embed = discord.Embed(
            title="Search Results: ",
            color=BRAND_COLOR,
            description="\n".join(str(t) for t in titles) or "No results.",
        )
        apply_footer(embed, self.bot, ctx.author)
        await ctx.send(embed=embed)

    @commands.hybrid_command(description="Show a summary of a Wikipedia article")
    async def wiki(self, ctx, *, query: str):
        await self._defer(ctx)

        def _fetch():
            page = _wiki().page(query)
            if not page.exists():
                return None
            # wikipedia-api>=0.6: page.images is a mapping of title ->
            # WikipediaImage (use .url); older versions yielded dicts.
            # Only sample the first few: large pages paginate many requests.
            values = page.images.values() if isinstance(page.images, dict) else page.images
            images = []
            for img in list(values)[:5]:
                url = img.get("url") if isinstance(img, dict) else getattr(img, "url", None)
                if url:
                    images.append(url)
            return page.title, page.summary or page.text[:1000], page.fullurl, images

        try:
            result = await asyncio.to_thread(_fetch)
        except Exception:
            await self._send_api_error(ctx)
            return
        if result is None:
            embed = discord.Embed(
                title="Not found: ",
                color=BRAND_COLOR,
                description=(
                    "Sorry, there are no Wikipedia articles with this title. "
                    "Try `/search <terms>` to find the correct article name."
                ),
            )
            embed.set_thumbnail(url=WIKI_LOGO)
            apply_footer(embed, self.bot, ctx.author)
            await ctx.send(embed=embed)
            return
        title, summary, url, images = result
        embed = discord.Embed(title=title, color=BRAND_COLOR, description=f"{summary[:2000]}")
        embed.set_thumbnail(url=random.choice(images) if images else WIKI_LOGO)
        apply_footer(embed, self.bot, ctx.author, timestamp=discord.utils.utcnow())
        await ctx.send(embed=embed, view=link_view(url, "Read on Wikipedia"))

    @commands.hybrid_command(description="Generate a QR code from text or a link")
    async def qr(self, ctx, *, arg: str):
        def _make_png() -> bytes:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(arg)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()

        png = await asyncio.to_thread(_make_png)
        await ctx.send("Your Qr code:", file=discord.File(io.BytesIO(png), filename="qr.png"))

    @commands.hybrid_command(description="Convert text into regional-indicator emojis")
    async def emojify(self, ctx, *, text: str):
        """Converts the alphabet and spaces into emoji"""
        formatted = re.sub(r"[^A-Za-z ]+", "", text).lower()
        if not formatted:
            await ctx.send("Remember to say what you want to convert!")
            return
        emojified = "_ _"
        for char in formatted:
            emojified += "     " if char == " " else f":regional_indicator_{char}: "
        if len(emojified) + 2 >= 2000:
            await ctx.send("Your message in emojis exceeds 2000 characters!")
        elif len(emojified) <= 25:
            await ctx.send("Your message could not be converted!")
        else:
            await ctx.reply(emojified)

    @commands.hybrid_command(aliases=["hex", "colour"], description="Show a colour swatch (random hex if omitted)")
    async def color(self, ctx, inputcolor: str = ""):
        """Randomly picks a color, or displays a hex color"""

        def _png(hexcode: str) -> bytes:
            img = Image.new("RGB", (64, 64), "#" + hexcode)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()

        if not inputcolor:
            randgb = lambda: random.randint(0, 255)  # noqa: E731
            hexcode = "%02X%02X%02X" % (randgb(), randgb(), randgb())
        elif inputcolor.startswith("#"):
            hexcode = inputcolor[1:]
            if len(hexcode) == 8:
                hexcode = hexcode[:-2]
            elif len(hexcode) != 6:
                await ctx.send("Make sure hex code is this format: `#7289DA`")
                return
        else:
            await ctx.send("Make sure hex code is this format: `#7289DA`")
            return
        try:
            rgbcode = str(tuple(int(hexcode[i : i + 2], 16) for i in (0, 2, 4)))
        except ValueError:
            await ctx.send("Make sure hex code is this format: `#7289DA`")
            return
        await ctx.send(f"`Hex: #{hexcode}`\n`RGB: {rgbcode}`")
        png = await asyncio.to_thread(_png, hexcode.upper())
        await ctx.send(file=discord.File(io.BytesIO(png), filename="color.png"))

    @commands.hybrid_command(description="Show a random r/me_irl meme")
    async def me_irl(self, ctx):
        await self._defer(ctx)
        try:
            data = await _get_json("https://meme-api.com/gimme/me_irl")
        except Exception:
            await self._send_api_error(ctx)
            return
        embed = discord.Embed(title="MEME!", description="xD", colour=BRAND_COLOR)
        embed.set_image(url=data["url"])
        apply_footer(embed, self.bot, ctx.author)
        view = link_view(data["postLink"], "Original post") if data.get("postLink") else None
        await ctx.send(embed=embed, view=view)


async def setup(bot):
    await bot.add_cog(fun(bot))
