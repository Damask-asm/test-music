import asyncio
import random
from config import Settings, validate_env, logger
from utils import load_proxies
from bot_core import VKMusicBot

async def main():
    print("=" * 50)
    print("🎵 VK MUSIC BOT")
    print("=" * 50)
    
    try:
        validate_env()
    except ValueError as e:
        print(e)
        return
    
    proxies = load_proxies()
    bot = VKMusicBot(Settings.ACCESS_TOKEN, int(Settings.USER_ID), proxies)
    
    if bot.proxies:
        print(f"🌐 Загружено {len(bot.proxies)} прокси")
    else:
        print("⚠️ Работаем без прокси")
    
    print(f"🎯 Трек: {Settings.TRACK_URL}")
    print(f"🔢 Прослушиваний: {Settings.PLAYS_COUNT}")
    print(f"⏱️ Задержка: {Settings.PLAY_DELAY} сек")
    print("=" * 50)
    
    for i in range(Settings.PLAYS_COUNT):
        logger.info(f"\n{'='*40}")
        
        success = await bot.play_track(Settings.TRACK_URL, i+1, Settings.PLAYS_COUNT)
        
        if i < Settings.PLAYS_COUNT - 1:
            wait_time = Settings.PLAY_DELAY + random.randint(-10, 30)
            logger.info(f"⏳ Ждем {wait_time} сек...")
            await asyncio.sleep(wait_time)
    
    print("\n" + "=" * 50)
    print("🏁 ГОТОВО!")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())