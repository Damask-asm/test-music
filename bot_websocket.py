# bot_websocket.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
import asyncio
import json
import random
import logging
import aiohttp
import re
import uuid
from typing import Optional, Dict
from datetime import datetime
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
LOG_DIR = Path("/app/logs")
LOG_DIR.mkdir(exist_ok=True, parents=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / "bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class VKWebSocketPlayer:
    """Эмуляция веб-плеера ВКонтакте"""
    
    def __init__(self, access_token: str, user_id: int):
        self.access_token = access_token
        self.user_id = user_id
        self.player_init_id = str(uuid.uuid4())
        self.session_id = random.randint(1000000, 9999999)
        
    async def get_track_info_by_url(self, track_url: str) -> Optional[Dict]:
        """
        Получение информации о треке через прямой парсинг страницы
        Это работает, даже если API не отвечает
        """
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(track_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        
                        # Ищем данные трека в HTML
                        # Вариант 1: Поиск в meta-тегах
                        title_match = re.search(r'<title>([^<]+)</title>', html)
                        if title_match:
                            title = title_match.group(1)
                            # Очищаем от лишнего
                            title = title.replace('：在线听', '').replace('ВКонтакте', '').strip()
                            
                            # Парсим исполнителя и название
                            parts = title.split('：')
                            if len(parts) >= 2:
                                artist = parts[0].strip()
                                track_name = parts[1].strip()
                            elif ' - ' in title:
                                artist, track_name = title.split(' - ', 1)
                            else:
                                artist = "Unknown"
                                track_name = title
                            
                            # Ищем длительность
                            duration_match = re.search(r'"duration":(\d+)', html)
                            duration = int(duration_match.group(1)) if duration_match else 180
                            
                            # Ищем ID трека
                            id_match = re.search(r'"id":(\d+),.*?"owner_id":(-?\d+)', html)
                            if id_match:
                                track_id_num = id_match.group(1)
                                owner_id = id_match.group(2)
                                full_id = f"{owner_id}_{track_id_num}"
                            else:
                                # Извлекаем из URL
                                url_match = re.search(r'audio(-?\d+_\d+)', track_url)
                                full_id = url_match.group(1) if url_match else "unknown"
                            
                            track_info = {
                                "id": full_id,
                                "owner_id": int(owner_id) if 'owner_id' in locals() else 0,
                                "track_id": int(track_id_num) if 'track_id_num' in locals() else 0,
                                "artist": artist,
                                "title": track_name,
                                "duration": duration,
                                "url": track_url
                            }
                            
                            logger.info(f"✅ Трек найден: {artist} - {track_name} ({duration} сек)")
                            return track_info
                    
                    logger.error(f"HTTP {response.status} при получении страницы")
                    return None
                    
        except Exception as e:
            logger.error(f"Ошибка получения информации о треке: {e}")
            return None
    
    async def get_track_info_by_id(self, track_id: str) -> Optional[Dict]:
        """
        Получение информации о треке по ID через альтернативный API
        """
        # Пробуем через execute метод
        url = "https://api.vk.com/method/execute"
        
        # Используем execute для получения аудио
        code = f"""
        var audio = API.audio.getById({{audio_ids: "{track_id}"}});
        return audio;
        """
        
        params = {
            "code": code,
            "access_token": self.access_token,
            "v": "5.131"
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if "response" in data and data["response"]:
                            track = data["response"][0]
                            return {
                                "id": track_id,
                                "owner_id": track.get("owner_id"),
                                "track_id": track.get("id"),
                                "artist": track.get("artist"),
                                "title": track.get("title"),
                                "duration": track.get("duration", 180),
                                "url": f"https://vk.com/audio{track_id}"
                            }
            except Exception as e:
                logger.debug(f"Execute метод не сработал: {e}")
        
        return None
    
    async def get_track_info(self, track_input: str) -> Optional[Dict]:
        """
        Получение информации о треке (автоматически выбирает метод)
        """
        # Если это URL, парсим страницу
        if track_input.startswith("http"):
            return await self.get_track_info_by_url(track_input)
        else:
            # Если это ID, пробуем через API
            return await self.get_track_info_by_id(track_input)
    
    async def send_playback_stats(self, track_id: str, position: int, duration: int):
        """Отправка статистики прослушивания через XHR_STATS"""
        stats_url = "https://vk.com/al_audio.php"
        
        listen_events = [
            {
                "t": position,
                "type": "play",
                "ts": int(datetime.now().timestamp() * 1000)
            }
        ]
        
        data = {
            "act": "stats",
            "al": "1",
            "audio": track_id,
            "duration": duration,
            "position": position,
            "listen_events": json.dumps(listen_events),
            "player_init_id": self.player_init_id,
            "ref": "audio_playlist",
            "source": "direct",
            "track_length": duration,
            "user_id": self.user_id
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://vk.com/audios",
            "Origin": "https://vk.com",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(stats_url, data=data, headers=headers) as response:
                    if response.status == 200:
                        logger.debug(f"📊 Статистика: {position}/{duration} сек")
                        return True
                    else:
                        logger.warning(f"HTTP {response.status} при отправке статистики")
                        return False
            except Exception as e:
                logger.error(f"Ошибка отправки статистики: {e}")
                return False
    
    async def emulate_playback(self, track_id: str, track_duration: int, track_name: str):
        """Эмуляция прослушивания"""
        # Слушаем от 30 до 60 секунд или до конца трека
        listen_duration = min(track_duration, random.randint(30, 60))
        
        logger.info(f"🎵 Начинаем прослушивание: {track_name}")
        logger.info(f"⏱️ Длительность: {listen_duration}/{track_duration} сек")
        
        # Отправляем статистику каждые 10 секунд
        for position in range(10, listen_duration + 1, 10):
            await asyncio.sleep(10)
            success = await self.send_playback_stats(track_id, position, track_duration)
            
            if success:
                logger.info(f"📈 Прогресс: {position}/{track_duration} сек")
            else:
                logger.warning(f"⚠️ Проблема на {position} сек")
        
        # Финальная статистика
        await self.send_playback_stats(track_id, listen_duration, track_duration)
        logger.info(f"✅ Прослушивание завершено!")
        return True
    
    async def play_track(self, track_input: str) -> bool:
        """Воспроизведение трека по URL или ID"""
        logger.info(f"Обработка: {track_input}")
        
        # Получаем информацию о треке
        track_info = await self.get_track_info(track_input)
        if not track_info:
            logger.error("❌ Не удалось получить информацию о треке")
            return False
        
        track_id = track_info.get("id")
        duration = track_info.get("duration", 180)
        track_name = f"{track_info.get('artist')} - {track_info.get('title')}"
        
        # Эмулируем прослушивание
        return await self.emulate_playback(track_id, duration, track_name)


async def main():
    """Основная функция"""
    print("=" * 60)
    print("🎵 VK MUSIC BOT - ЭМУЛЯЦИЯ ПЛЕЕРА")
    print("=" * 60)
    
    if os.getenv("INTERACTIVE", "true").lower() == "true":
        # Интерактивный режим
        access_token = input("\n🔑 Введите access_token: ").strip()
        user_id = int(input("👤 Введите VK ID: ").strip())
        track_input = input("🎵 Введите URL трека: ").strip()
        plays = int(input("🔢 Количество прослушиваний: ").strip())
        delay = int(input("⏱️ Задержка (сек): ").strip() or "60")
    else:
        # Режим из .env
        access_token = os.getenv("VK_ACCESS_TOKEN")
        user_id = int(os.getenv("VK_USER_ID", "0"))
        track_input = os.getenv("TRACK_URL")
        plays = int(os.getenv("PLAYS_COUNT", "3"))
        delay = int(os.getenv("PLAY_DELAY", "60"))
    
    if not access_token or not user_id or not track_input:
        logger.error("❌ Настройте .env: VK_ACCESS_TOKEN, VK_USER_ID, TRACK_URL")
        print("\n📝 Пример .env:")
        print("VK_ACCESS_TOKEN=vk1.a.ваш_токен")
        print("VK_USER_ID=472750744")
        print("TRACK_URL=https://vk.com/audio-2001669249_129669249")
        print("PLAYS_COUNT=5")
        print("PLAY_DELAY=60")
        return
    
    bot = VKWebSocketPlayer(access_token, user_id)
    
    for i in range(plays):
        logger.info(f"\n{'='*40}")
        logger.info(f"📀 Прослушивание {i+1}/{plays}")
        logger.info(f"{'='*40}")
        
        success = await bot.play_track(track_input)
        
        if success:
            logger.info(f"✅ Прослушивание {i+1} засчитано!")
        else:
            logger.error(f"❌ Ошибка при прослушивании {i+1}")
        
        if i < plays - 1:
            actual_delay = delay + random.randint(-10, 30)
            logger.info(f"⏳ Ожидание {actual_delay} сек...")
            await asyncio.sleep(actual_delay)
    
    print("\n" + "=" * 60)
    print("🏁 НАКРУТКА ЗАВЕРШЕНА!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())