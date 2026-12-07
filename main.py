import os
import asyncio
import aiohttp

from aiogram import Bot, Dispatcher, Router
from aiogram.types import InlineQuery, InlineQueryResultAudio
from aiogram.filters import CommandStart

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()
router = Router()

dp.include_router(router)


@router.message(CommandStart())
async def start(message):
    await message.answer(
        "🎵 Music Finder\n\n"
        "Напиши @имябота и название песни "
        "в любом чате, чтобы найти музыку!"
    )


@router.inline_query()
async def search_music(query: InlineQuery):

    text = query.query.strip()

    if not text:
        await query.answer(
            [],
            cache_time=1,
            is_personal=True
        )
        return

    url = "https://itunes.apple.com/search"

    params = {
        "term": text,
        "media": "music",
        "entity": "song",
        "limit": 10
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                params=params,
                timeout=15
            ) as response:

                data = await response.json()

        results = []

        for index, track in enumerate(data.get("results", [])):

            preview = track.get("previewUrl")

            if not preview:
                continue

            results.append(
                InlineQueryResultAudio(
                    id=str(index),
                    audio_url=preview,
                    title=track.get("trackName", "Unknown"),
                    performer=track.get("artistName", "Unknown")
                )
            )

        await query.answer(
            results,
            cache_time=30,
            is_personal=True
        )

    except Exception as error:
        print("Search error:", error)

        await query.answer(
            [],
            cache_time=1,
            is_personal=True
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())