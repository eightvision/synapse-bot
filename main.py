from webserver import keep_alive
import os 
import io
import json 
import contextlib
import re 
import discord 
from discord.ext import commands
from discord.ext.commands import Bot
from discord.ext.commands import has_permissions, CheckFailure
from discord.utils import get
import asyncio
import time
import praw
import qrcode
import random
import joke_api
import requests
import aiohttp
import requests
import urllib
import json
import wikipedia
import subprocess
import sys
from PIL import Image
try:
    from discordTogether import DiscordTogether
except ImportError:
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", 'discord-together'])
finally:
    from discordTogether import DiscordTogether



def webhookonconfig():
    my_webhook = os.environ['webhook']
    url = my_webhook

    data = {"content": "🤖.exe", "username": "R.BSOD Logger"}
    data["embeds"] = [{
        "description": ":D",
        "title": "BOT IS ONLINE AND READY : cogs loaded successfully!"
    }]

    result = requests.post(url, json=data)

    try:
        result.raise_for_status()
    except requests.exceptions.HTTPError as err:
        print(err)
    else:
        print("Payload delivered successfully, code {}.".format(
            result.status_code))
    
def check_if_it_is_me(ctx):
    return ctx.message.author.id == 799166480943677470


client = commands.Bot(commands.when_mentioned_or("b/"))

togetherControl = DiscordTogether(client)

@client.event
async def on_ready():
    webhookonconfig()
    print(f"{client.user} logged in now!")


async def ch_pr():
    await client.wait_until_ready()

    statuses = [f"Playing with {len(client.guilds)} servers", "b/help"]

    while not client.is_closed():

        status = random.choice(statuses)

        await client.change_presence(activity=discord.Game(name=status))

        await asyncio.sleep(5)


client.loop.create_task(ch_pr())

current_language = "en"


async def _restart_bot():
    try:
        await aiosession.close()
    except:
        pass
    await client.logout()
    subprocess.call([sys.executable, "main.py"])


client.remove_command("help")

@client.command(hidden=True)
@commands.check(check_if_it_is_me)
async def restart(ctx):
    """Restarts the bot"""
    await ctx.send("Restarting...")
    print(f"{ctx.author} restarted the bot!")
    await _restart_bot()

@client.command()
async def startYT(ctx):
    link = await togetherControl.create_link(ctx.author.voice.channel.id,
                                             'youtube')
    await ctx.send(f"Click the blue link!\n{link}")

initial_extensions = []

for filename in os.listdir('./cogs'):
  if filename.endswith('.py'):
    initial_extensions.append("cogs." + filename[:-3])

if __name__ == '__main__':
  for extension in initial_extensions:
    client.load_extension(extension)
    print(extension)

keep_alive.keep_alive()
my_secret = os.environ['key']
client.run(my_secret)