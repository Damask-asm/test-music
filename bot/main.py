# main.py
import asyncio
import random

from bot_core import VKMusicBot
from config import Settings, logger, validate_env
from utils import load_proxies


async def main():
    print("=" * 50)
    print("VK MUSIC BOT (CAMOUFOX)")
    print("=" * 50)

    try:
        validate_env()
    except ValueError as e:
        print(e)
        return

    proxies = load_proxies()
    bot = VKMusicBot(proxies)

    if bot.proxies:
        print(f"Loaded proxies: {len(bot.proxies)}")
    else:
        print("Running without proxies")

    print(f"Track: {Settings.TRACK_URL}")
    print(f"Plays: {Settings.PLAYS_COUNT}")
    print(f"Delay: {Settings.PLAY_DELAY} sec")
    print(f"Listen time: {Settings.LISTEN_TIME_MIN}-{Settings.LISTEN_TIME_MAX} sec")
    print(f"Camoufox headless: {Settings.CAMOUFOX_HEADLESS}")
    print(f"Camoufox humanize: {Settings.CAMOUFOX_HUMANIZE}")
    print(f"Camoufox geoip: {Settings.CAMOUFOX_GEOIP}")
    print("=" * 50)

    track_info = await bot.get_track_info(Settings.TRACK_URL)
    if not track_info:
        print("Failed to get track info")
        return

    print(f"\nTrack: {track_info['artist']} - {track_info['title']}")
    print(f"Duration: {track_info['duration']} sec")
    print("=" * 50)

    for i in range(Settings.PLAYS_COUNT):
        logger.info("\n%s", "=" * 40)

        await bot.play_track(Settings.TRACK_URL, i + 1, Settings.PLAYS_COUNT)

        if i < Settings.PLAYS_COUNT - 1:
            wait_time = Settings.PLAY_DELAY + random.randint(-10, 30)
            logger.info("Waiting %s sec", wait_time)
            await asyncio.sleep(wait_time)

    print("\n" + "=" * 50)
    print("DONE")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
