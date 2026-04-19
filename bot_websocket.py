# bot_websocket.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
import asyncio
import json
import random
import logging
import aiohttp
import re
import uuid
from datetime import datetime
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Список User-Agent для ротации
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
]

def load_proxies():
    """Загрузка прокси из файла"""
    proxies = []
    proxy_file = Path("proxy.txt")
    
    if not proxy_file.exists():
        logger.warning("Файл proxy.txt не найден, работаем без прокси")
        return proxies
    
    try:
        with open(proxy_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if not line.startswith(('http://', 'https://', 'socks4://', 'socks5://')):
                        line = f"http://{line}"
                    proxies.append(line)
        
        logger.info(f"✅ Загружено {len(proxies)} прокси")
        return proxies
    except Exception as e:
        logger.error(f"Ошибка загрузки прокси: {e}")
        return []


class VKMusicBot:
    def __init__(self, access_token: str, user_id: int):
        self.access_token = access_token
        self.user_id = user_id
        self.proxies = load_proxies()
        self.working_proxies = []
        self.failed_proxies = set()
        
        # Куки для обхода защиты (возьмите из браузера!)
        self.cookies = {
            'remixlang': '0',
            'remixstid': '...',  # Нужно взять из браузера
        }
    
    def get_random_proxy(self):
        """Получить случайный прокси"""
        if self.proxies:
            available = [p for p in self.proxies if p not in self.failed_proxies]
            if available:
                return random.choice(available)
            return random.choice(self.proxies)
        return None
    
    def get_random_user_agent(self):
        """Получить случайный User-Agent"""
        return random.choice(USER_AGENTS)
    
    async def get_track_info(self, track_url: str):
        """Получить информацию о треке"""
        
        # ПЕРВАЯ ПОПЫТКА - БЕЗ ПРОКСИ
        logger.info("🌐 Попытка 1 БЕЗ прокси")
        
        track = await self._fetch_track_info(track_url, None)
        if track:
            return track
        
        # ЕСЛИ НЕ ПОЛУЧИЛОСЬ - ПРОБУЕМ С ПРОКСИ
        logger.info("⚠️ Без прокси не получилось, пробуем с прокси...")
        
        for attempt in range(2, 6):
            proxy = self.get_random_proxy()
            if not proxy:
                break
                
            logger.info(f"🌐 Попытка {attempt} с прокси: {proxy[:50]}...")
            
            track = await self._fetch_track_info(track_url, proxy)
            if track:
                self.working_proxies.append(proxy)
                return track
            else:
                self.failed_proxies.add(proxy)
        
        logger.error("❌ ВСЕ ПОПЫТКИ ИСЧЕРПАНЫ")
        return None
    
    async def _fetch_track_info(self, track_url: str, proxy: str = None):
        """Внутренний метод для получения информации о треке"""
        headers = {
            "User-Agent": self.get_random_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3",
            "Accept-Encoding": "gzip, deflate, br",
            "Host": "vk.com",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Cache-Control": "max-age=0"
        }
        
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=20)
        
        try:
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.get(
                    track_url, 
                    headers=headers, 
                    proxy=proxy, 
                    ssl=False, 
                    allow_redirects=True,
                    cookies=self.cookies  # Добавляем куки
                ) as response:
                    logger.info(f"HTTP Статус: {response.status}")
                    
                    if response.status == 200:
                        html = await response.text()
                        
                        # Проверяем на ошибки
                        if "У вас большие запросы" in html:
                            logger.warning("VK вернул страницу с ошибкой 'У вас большие запросы'")
                            return None
                        
                        if "1003" in html or "Direct IP access" in html:
                            logger.warning("Cloudflare блокирует запрос")
                            return None
                        
                        # Парсим title
                        title_match = re.search(r'<title>([^<]+)</title>', html)
                        if not title_match:
                            logger.error("Не найден title")
                            return None
                        
                        title = title_match.group(1)
                        title = title.replace('ВКонтакте', '').replace('| VK', '').replace('слушать онлайн', '').strip()
                        
                        # Извлекаем исполнителя и название
                        if ' - ' in title:
                            artist, track_name = title.split(' - ', 1)
                        elif '—' in title:
                            artist, track_name = title.split('—', 1)
                        elif '–' in title:
                            artist, track_name = title.split('–', 1)
                        else:
                            # Пробуем найти исполнителя в HTML
                            artist_match = re.search(r'data-testid="MusicAudio_Author"[^>]*>.*?<a[^>]*>([^<]+)</a>', html, re.DOTALL)
                            if artist_match:
                                artist = artist_match.group(1).strip()
                                track_name = title
                            else:
                                artist = "Unknown"
                                track_name = title
                        
                        # Длительность
                        duration_match = re.search(r'"duration":(\d+)', html)
                        duration = int(duration_match.group(1)) if duration_match else 180
                        
                        # ID трека
                        audio_id_match = re.search(r'audio(-?\d+_\d+)', track_url)
                        track_id = audio_id_match.group(1) if audio_id_match else "unknown"
                        
                        logger.info(f"✅ Трек найден: {artist} - {track_name}")
                        return {
                            "id": track_id,
                            "artist": artist.strip(),
                            "title": track_name.strip(),
                            "duration": duration
                        }
                    else:
                        logger.warning(f"HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            return None
    
    async def send_stats(self, track_id: str, position: int, duration: int, player_id: str):
        """Отправить статистику прослушивания"""
        url = "https://vk.com/al_audio.php"
        
        data = {
            "act": "stats",
            "al": "1",
            "audio": track_id,
            "duration": duration,
            "position": position,
            "listen_events": json.dumps([{
                "t": position,
                "type": "play",
                "ts": int(datetime.now().timestamp() * 1000)
            }]),
            "player_init_id": player_id,
            "ref": "audio_playlist",
            "source": "direct",
            "track_length": duration,
            "user_id": self.user_id
        }
        
        headers = {
            "User-Agent": self.get_random_user_agent(),
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://vk.com/audios",
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://vk.com"
        }
        
        proxy = self.get_random_proxy() if self.proxies else None
        
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.post(
                    url, 
                    data=data, 
                    headers=headers, 
                    proxy=proxy, 
                    ssl=False,
                    cookies=self.cookies
                ) as response:
                    if response.status == 200:
                        text = await response.text()
                        # Проверяем ответ
                        if '"error"' in text:
                            logger.warning(f"Stats error in response: {text[:100]}")
                            return False
                        return True
                    else:
                        logger.warning(f"Stats HTTP {response.status}")
                        return False
        except Exception as e:
            logger.debug(f"Stats error: {e}")
            return False
    
    async def play_track(self, track_url: str, play_num: int, total: int):
        """Воспроизвести трек"""
        player_id = str(uuid.uuid4())
        
        logger.info(f"🎵 [{play_num}/{total}] Получаем информацию о треке...")
        
        track = await self.get_track_info(track_url)
        if not track:
            logger.error(f"❌ [{play_num}/{total}] Не удалось получить информацию")
            return False
        
        logger.info(f"📀 [{play_num}/{total}] {track['artist']} - {track['title']}")
        
        listen_time = min(track['duration'], random.randint(30, 60))
        logger.info(f"⏱️ [{play_num}/{total}] Слушаем {listen_time} сек...")
        
        success_count = 0
        for position in range(10, listen_time + 1, 10):
            await asyncio.sleep(10)
            success = await self.send_stats(track['id'], position, track['duration'], player_id)
            if success:
                success_count += 1
                logger.info(f"📈 [{play_num}/{total}] Прогресс: {position}/{track['duration']} сек")
        
        await self.send_stats(track['id'], listen_time, track['duration'], player_id)
        
        if success_count > 0:
            logger.info(f"✅ [{play_num}/{total}] Прослушивание завершено! (отправлено {success_count} статусов)")
            return True
        else:
            logger.warning(f"⚠️ [{play_num}/{total}] Статистика не отправлена")
            return False


async def main():
    print("=" * 50)
    print("🎵 VK MUSIC BOT")
    print("=" * 50)
    
    access_token = os.getenv("VK_ACCESS_TOKEN")
    user_id = os.getenv("VK_USER_ID")
    track_url = os.getenv("TRACK_URL")
    plays = int(os.getenv("PLAYS_COUNT", "3"))
    delay = int(os.getenv("PLAY_DELAY", "60"))
    
    if not access_token or not user_id or not track_url:
        print("❌ Ошибка: Проверьте .env файл")
        return
    
    bot = VKMusicBot(access_token, int(user_id))
    
    print(f"🎯 Трек: {track_url}")
    print(f"🔢 Прослушиваний: {plays}")
    print(f"⏱️ Задержка: {delay} сек")
    print("=" * 50)
    
    for i in range(plays):
        logger.info(f"\n{'='*40}")
        
        success = await bot.play_track(track_url, i+1, plays)
        
        if i < plays - 1:
            wait_time = delay + random.randint(-10, 30)
            logger.info(f"⏳ Ждем {wait_time} сек...")
            await asyncio.sleep(wait_time)
    
    print("\n" + "=" * 50)
    print("🏁 ГОТОВО!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())