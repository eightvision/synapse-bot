import discord
import requests
from discord.ext import commands
import joke_api
import praw
import aiohttp
import qrcode
import os
import random
from PIL import Image
# NOTE(phase-3): import-time env/praw/wikipedia removed so the cog loads
# offline; real lazy clients land in the fun-cog phase. `reddit`/`wikipedia`
# names kept so existing command bodies import cleanly until then.
wikipedia = None

current_lang = "en"


def _make_reddit():
    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    if not client_id or not client_secret:
        return None
    return praw.Reddit(
        client_id=client_id, client_secret=client_secret, user_agent="Memes"
    )


reddit = _make_reddit()
                     
class fun(commands.Cog):

  def __init__(self, client):
    self.client = client
  
  @commands.command()
  async def cat(self, ctx):
    response = requests.get('https://aws.random.cat/meow')
    data = response.json()
    embed = discord.Embed(title='Kitty Cat 🐈',
                          description='Cats :star_struck:',
                          colour=discord.Colour.purple())
    embed.set_image(url=data['file'])
    embed.set_footer(text="")
    await ctx.send(embed=embed)
  
  @commands.command()
  async def wasted(self, ctx, member: discord.Member = None):
    if member == None:
        member = ctx.author
    url = member.avatar_url_as(format=None, static_format='png', size=1024)
    mbed = discord.Embed(title='Snap!', color=discord.Colour.purple())
    mbed.set_image(
        url=f"https://some-random-api.ml/canvas/wasted?avatar={url}")
    mbed.set_footer(text=f'Wasted | Requested by {ctx.author}')
    await ctx.send(embed=mbed)
  
  @commands.command()
  async def meme(self, ctx):
    memes_submissions = reddit.subreddit('memes').hot()
    post_to_pick = random.randint(1, 10)
    for i in range(0, post_to_pick):
        submission = next(x for x in memes_submissions if not x.stickied)
    embed = discord.Embed(title='MEME!',
                          description='xD',
                          colour=discord.Colour.purple())
    embed.set_image(url=submission.url)
    embed.set_footer(text=f"Requested by {ctx.author}")
    await ctx.send(embed=embed)
  
  @commands.command()
  async def joke(self, ctx):
    joke = joke_api.get_joke()
    await ctx.send(joke['setup'] + '\n' + joke['punchline'])
  
  
  @commands.command()
  async def lyrics(self, ctx, artist, *, title):
      async with aiohttp.ClientSession() as session:
          async with session.get(
                  f"https://api.lyrics.ovh/v1/{artist}/{title}") as response:
              data = await response.json()
              lyrics = data['lyrics']
              if lyrics is None:
                  await ctx.send(
                      "Song not found! Please enter correct Artist and Song title"
                  )
              if len(lyrics) > 2048:
                  lyrics = lyrics[:2048]
              embed = discord.Embed(title=f"{title}",
                                    description=f"{lyrics}",
                                    color=0xa3a3ff)
              await ctx.send(embed=embed)
      await session.close()
 
  @commands.command()
  async def search(self, ctx, message=None):
    wikiserc = wikipedia.search(message)
    embed = discord.Embed(title="Search Results: ",
                          color=0xe74c3c,
                          description=wikiserc)
    await ctx.send(embed=embed)


  @commands.command()
  async def wiki(self, ctx):
    global current_lang

    msg = ctx.message.content.split(" ")
    request = msg[2:]
    request = " ".join(request)

    #Checks if the request is valid
    try:
        pagecontent = wikipedia.page(request)
        pagetext = wikipedia.summary(request, sentences=5)

        #Try to get random image from the article to display.
        #If there are no pictures, it wil set it to the default wkikipedia picture
        try:
            thumbnail = pagecontent.images[randint(0, len(pagecontent.images))]

        except:
            thumbnail = "https://www.wikipedia.org/static/images/project-logos/{}wiki.png".format(
                current_language)

        embed = discord.Embed(title=request,
                              color=0,
                              description=pagetext +
                              "\n\n[Read further]({})".format(pagecontent.url))
        embed.set_thumbnail(url=thumbnail)
        await ctx.send(embed=embed)

    except wikipedia.DisambiguationError:

        NotSpecificRequestErrorMessage = """Sorry, your search request wasn't specific enough. Please try '?wiki search (your request)[this does'nt work due to some reason]'. This will display all wikipedia articles with your search request. You can than copy the correct result and put that in /a display."""
        embed = discord.Embed(title="Bad request: ",
                              color=0xe74c3c,
                              description=NotSpecificRequestErrorMessage)
        embed.set_thumbnail(
            url=
            "https://www.wikipedia.org/static/images/project-logos/{}wiki.png".
            format(current_language))
        await ctx.send(embed=embed)

    except wikipedia.PageError:

        NoResultErrorMessage = "Sorry, there are no Wikipedia articles with this title. Please try '?wiki search (your request)[does'nt work sorry]' to look up Wikipedia article name's"
        embed = discord.Embed(title="Not found: ",
                              color=0xe74c3c,
                              description=NoResultErrorMessage)
        embed.set_thumbnail(
            url=
            "https://www.wikipedia.org/static/images/project-logos/{}wiki.png".
            format(current_language))
        await ctx.send(embed=embed)

    #Handle random errors
    except Exception as error:
        error = str(error)
        await ctx.send("Sorry, a random error occurred. Please try again.")
        print(error)
  
  @commands.command()
  async def qr(self, ctx, *, arg):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(arg)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save('qr.png')
    file = discord.File("qr.png", filename="qr.png")
    await ctx.send("Your Qr code:", file=file)
  
  @commands.command(helpinfo='For when plain text just is not enough')
  async def emojify(self, ctx, *, text: str):
    '''
    Converts the alphabet and spaces into emoji
    '''
    author = ctx.message.author
    emojified = '_ _'
    formatted = re.sub(r'[^A-Za-z ]+', "", text).lower()
    if text == '':
        await ctx.send('Remember to say what you want to convert!')
    else:
        for i in formatted:
            if i == ' ':
                emojified += '     '
            else:
                emojified += ':regional_indicator_{}: '.format(i)
        if len(emojified) + 2 >= 2000:
            await ctx.send('Your message in emojis exceeds 2000 characters!')
        if len(emojified) <= 25:
            await ctx.send('Your message could not be converted!')
        else:
            await ctx.reply(emojified)
  
  @commands.command(helpinfo='Picks a random hex color', aliases=['hex', 'colour'])
  async def color(self, ctx, inputcolor=''):
    '''
    Randomly picks a color, or displays a hex color
    '''
    if inputcolor == '':
        randgb = lambda: random.randint(0, 255)
        hexcode = '%02X%02X%02X' % (randgb(), randgb(), randgb())
        rgbcode = str(tuple(int(hexcode[i:i + 2], 16) for i in (0, 2, 4)))
        await ctx.send('`Hex: #' + hexcode + '`\n`RGB: ' + rgbcode + '`')
        heximg = Image.new("RGB", (64, 64), '#' + hexcode)
        heximg.save("color.png")
        await ctx.send(file=discord.File('color.png'))
    else:
        if inputcolor.startswith('#'):
            hexcode = inputcolor[1:]
            if len(hexcode) == 8:
                hexcode = hexcode[:-2]
            elif len(hexcode) != 6:
                await ctx.send('Make sure hex code is this format: `#7289DA`')
            rgbcode = str(tuple(int(hexcode[i:i + 2], 16) for i in (0, 2, 4)))
            await ctx.send('`Hex: #' + hexcode + '`\n`RGB: ' + rgbcode + '`')
            heximg = Image.new("RGB", (64, 64), '#' + hexcode)
            heximg.save("color.png")
            await ctx.send(file=discord.File('color.png'))
        else:
            await ctx.send('Make sure hex code is this format: `#7289DA`')
  
  @commands.command()
  async def me_irl(self, ctx):
    response = requests.get('https://meme-api.herokuapp.com/gimme/me_irl')
    data = response.json()
    embed = discord.Embed(title='MEME!',
                          description='xD',
                          colour=discord.Colour.purple())
    embed.set_image(url=data['url'])
    embed.set_footer(text="")
    await ctx.send(embed=embed)
  
async def setup(client):
  await client.add_cog(fun(client))


