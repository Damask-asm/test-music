# main.py
import asyncio
import random
from config import Settings, validate_env, logger
from utils import load_proxies
from bot_core import VKMusicBot

async def main():
    print("=" * 50)
    print("🎵 VK MUSIC BOT (SELENIUM)")
    print("=" * 50)
    
    try:
        validate_env()
    except ValueError as e:
        print(e)
        return
    
    proxies = load_proxies()
    bot = VKMusicBot(proxies)
    
    if bot.proxies:
        print(f"🌐 Загружено {len(bot.proxies)} прокси")
    else:
        print("⚠️ Работаем без прокси")
    
    print(f"🎯 Трек: {Settings.TRACK_URL}")
    print(f"🔢 Прослушиваний: {Settings.PLAYS_COUNT}")
    print(f"⏱️ Задержка: {Settings.PLAY_DELAY} сек")
    print(f"🎧 Время прослушивания: {Settings.LISTEN_TIME_MIN}-{Settings.LISTEN_TIME_MAX} сек")
    print("=" * 50)
    
    # Сначала получаем информацию о треке (без прокси)
    track_info = await bot.get_track_info(Settings.TRACK_URL)
    if not track_info:
        print("❌ Не удалось получить информацию о треке")
        return
    
    print(f"\n📀 Трек: {track_info['artist']} - {track_info['title']}")
    print(f"⏱️ Длительность: {track_info['duration']} сек")
    print("=" * 50)
    
    # Запускаем прослушивания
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