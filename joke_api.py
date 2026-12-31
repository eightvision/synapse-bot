"""Async Official Joke API client."""

import aiohttp

URL = "https://official-joke-api.appspot.com/random_joke"


async def get_joke() -> dict | None:
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            async with session.get(URL) as response:
                if response.status != 200:
                    return None
                return await response.json()
    except (aiohttp.ClientError, TimeoutError):
        return None
