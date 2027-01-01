"""Async joke client.

Primary: JokeAPI v2 (twopart, safe-mode). Fallback: Official Joke API
 known to return HTTP 503 for extended periods. Both normalize to
{"setup": str, "punchline": str}; returns None if both are unavailable.
"""

import aiohttp

JOKEAPI_URL = (
    "https://v2.jokeapi.dev/joke/Any?type=twopart&safe-mode"
    "&blacklistFlags=nsfw,religious,political,racist,sexist,explicit"
)
OFFICIAL_URL = "https://official-joke-api.appspot.com/random_joke"


def _normalize_jokeapi(data: dict) -> dict | None:
    if data.get("error") or data.get("type") != "twopart":
        return None
    setup, punchline = data.get("setup"), data.get("delivery")
    if not setup or not punchline:
        return None
    return {"setup": setup, "punchline": punchline}


async def _fetch_json(session: aiohttp.ClientSession, url: str) -> dict | None:
    try:
        async with session.get(url) as response:
            if response.status != 200:
                return None
            return await response.json()
    except (aiohttp.ClientError, TimeoutError):
        return None


async def get_joke() -> dict | None:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        data = await _fetch_json(session, JOKEAPI_URL)
        if data:
            joke = _normalize_jokeapi(data)
            if joke:
                return joke
        data = await _fetch_json(session, OFFICIAL_URL)
        if data and data.get("setup") and data.get("punchline"):
            return {"setup": data["setup"], "punchline": data["punchline"]}
    return None
