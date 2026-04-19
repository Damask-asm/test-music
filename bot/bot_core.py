# bot_core.py
import asyncio
import json
import random
import aiohttp
import re
import uuid
from datetime import datetime

from config import logger
from utils import get_random_proxy, get_random_user_agent

class VKMusicBot:
    def __init__(self, access_token: str, user_id: int, proxies: list = None):
        self.access_token = access_token
        self.user_id = user_id
        self.proxies = proxies if proxies is not None else []
        self.working_proxies = []
        self.failed_proxies = set()
    
    def get_random_proxy(self):
        """Получить случайный прокси"""
        if self.proxies:
            available = [p for p in self.proxies if p not in self.failed_proxies]
            if available:
                proxy = random.choice(available)
            else:
                proxy = random.choice(self.proxies)
            
            proxy_clean = proxy.split('@')[-1] if '@' in proxy else proxy
            logger.debug(f"Выбран прокси: {proxy_clean}")
            return proxy
        return None
    
    def mark_proxy_failed(self, proxy: str):
        """Пометить прокси как нерабочий"""
        self.failed_proxies.add(proxy)
        logger.debug(f"Прокси в черный список: {proxy[:50]}... (всего {len(self.failed_proxies)})")
    
    async def get_track_info(self, track_url: str):
        """Получить информацию о треке - ВСЕГДА БЕЗ ПРОКСИ"""
        logger.info(f"🌐 Получаем информацию о треке БЕЗ прокси")
        
        headers = {
            "User-Agent": get_random_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3",
            "Host": "vk.com"
        }
        
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=20)
        
        try:
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.get(track_url, headers=headers, allow_redirects=True) as response:
                    logger.info(f"HTTP Статус: {response.status}")
                    
                    if response.status == 200:
                        html = await response.text()
                        
                        # ОТЛАДКА: сохраняем HTML
                        with open('debug_track.html', 'w', encoding='utf-8') as f:
                            f.write(html)
                        logger.info("📝 HTML сохранен в debug_track.html")
                        
                        # Проверяем наличие ключевых элементов
                        if 'data-testid="MusicAudio_Author"' in html:
                            logger.info("✅ Найден data-testid='MusicAudio_Author'")
                        if 'data-testid="AudioAudioPage_Title"' in html:
                            logger.info("✅ Найден data-testid='AudioAudioPage_Title'")
                        
                        # Ищем исполнителя - несколько вариантов
                        artist = "Unknown"
                        
                        # Вариант 1: ссылка внутри data-testid
                        artist_match = re.search(r'data-testid="MusicAudio_Author"[^>]*>\s*<a[^>]*>([^<]+)</a>', html, re.DOTALL)
                        if artist_match:
                            artist = artist_match.group(1).strip()
                            logger.info(f"DEBUG: artist found (variant 1): {artist}")
                        
                        # Вариант 2: span внутри data-testid
                        if artist == "Unknown":
                            artist_match = re.search(r'data-testid="MusicAudio_Author"[^>]*>.*?<span[^>]*>([^<]+)</span>', html, re.DOTALL)
                            if artist_match:
                                artist = artist_match.group(1).strip()
                                logger.info(f"DEBUG: artist found (variant 2): {artist}")
                        
                        # Вариант 3: класс vkitAudioArtists__artist
                        if artist == "Unknown":
                            artist_match = re.search(r'class="[^"]*vkitAudioArtists__artist[^"]*"[^>]*>.*?<span[^>]*>([^<]+)</span>', html, re.DOTALL)
                            if artist_match:
                                artist = artist_match.group(1).strip()
                                logger.info(f"DEBUG: artist found (variant 3): {artist}")
                        
                        # Ищем название трека
                        track_name = "Unknown"
                        
                        # Вариант 1: data-testid
                        title_div = re.search(r'data-testid="AudioAudioPage_Title"[^>]*>([^<]+)</div>', html)
                        if title_div:
                            track_name = title_div.group(1).strip()
                            logger.info(f"DEBUG: title found (variant 1): {track_name}")
                        
                        # Вариант 2: с h2 внутри
                        if track_name == "Unknown":
                            title_div = re.search(r'data-testid="AudioAudioPage_Title"[^>]*>([^<]+)<h2', html)
                            if title_div:
                                track_name = title_div.group(1).strip()
                                logger.info(f"DEBUG: title found (variant 2): {track_name}")
                        
                        # Вариант 3: из title страницы
                        if track_name == "Unknown":
                            title_match = re.search(r'<title>([^<]+)</title>', html)
                            if title_match:
                                page_title = title_match.group(1).strip()
                                logger.info(f"DEBUG: page title: {page_title}")
                                page_title = page_title.replace('ВКонтакте', '').replace('| VK', '').strip()
                                
                                # Пробуем разделить
                                if ' - ' in page_title:
                                    parts = page_title.split(' - ', 1)
                                    if artist == "Unknown":
                                        artist = parts[0].strip()
                                    track_name = parts[1].strip()
                                elif '—' in page_title:
                                    parts = page_title.split('—', 1)
                                    if artist == "Unknown":
                                        artist = parts[0].strip()
                                    track_name = parts[1].strip()
                                else:
                                    track_name = page_title
                                logger.info(f"DEBUG: from title: artist={artist}, track={track_name}")
                        
                        # Если название все еще не найдено - ищем в JSON
                        if track_name == "Unknown" or artist == "Unknown":
                            # Ищем JSON с данными
                            json_match = re.search(r'<script[^>]*type="application/json"[^>]*>([^<]+)</script>', html)
                            if json_match:
                                try:
                                    data = json.loads(json_match.group(1))
                                    logger.info(f"DEBUG: found JSON data")
                                    # Рекурсивно ищем title и artist
                                except:
                                    pass
                        
                        # Длительность
                        duration_match = re.search(r'"duration":(\d+)', html)
                        duration = int(duration_match.group(1)) if duration_match else 180
                        
                        # ID трека из URL
                        audio_id_match = re.search(r'audio(-?\d+_\d+)', track_url)
                        track_id = audio_id_match.group(1) if audio_id_match else "unknown"
                        
                        # Очищаем от лишних пробелов
                        artist = artist.strip()
                        track_name = track_name.strip()
                        
                        # Если название содержит исполнителя - убираем
                        if artist != "Unknown" and artist in track_name:
                            track_name = track_name.replace(artist, '').strip()
                            if track_name.startswith(('-', '—', '–')):
                                track_name = track_name[1:].strip()
                        
                        logger.info(f"✅ Трек найден: {artist} - {track_name} (ID: {track_id})")
                        return {
                            "id": track_id,
                            "artist": artist,
                            "title": track_name,
                            "duration": duration
                        }
                        
        except Exception as e:
            logger.error(f"Ошибка получения информации о треке: {e}")
            import traceback
            traceback.print_exc()
        
        return None



    async def send_stats(self, track_id: str, position: int, duration: int, player_id: str, use_proxy: bool = True):
        """Отправить статистику прослушивания - ЧЕРЕЗ ПРОКСИ если use_proxy=True"""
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
            "User-Agent": get_random_user_agent(),
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://vk.com/audios",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        # Используем прокси для статистики
        proxy = self.get_random_proxy() if (use_proxy and self.proxies) else None
        
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.post(url, data=data, headers=headers, proxy=proxy, ssl=False) as response:
                    if response.status == 200:
                        logger.debug(f"✅ Stats sent (position={position})")
                        return True
                    else:
                        logger.warning(f"Stats HTTP {response.status}")
                        if proxy:
                            self.mark_proxy_failed(proxy)
                        return False
        except Exception as e:
            logger.debug(f"Stats error: {e}")
            if proxy:
                self.mark_proxy_failed(proxy)
            return False
    
    async def play_track(self, track_url: str, play_num: int, total: int):
        """Воспроизвести трек"""
        player_id = str(uuid.uuid4())
        
        logger.info(f"🎵 [{play_num}/{total}] Получаем информацию о треке...")
        
        # Получаем информацию БЕЗ прокси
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
            # Отправляем статистику ЧЕРЕЗ ПРОКСИ
            success = await self.send_stats(track['id'], position, track['duration'], player_id, use_proxy=True)
            if success:
                success_count += 1
                logger.info(f"📈 [{play_num}/{total}] Прогресс: {position}/{track['duration']} сек")
        
        # Финальная статистика тоже через прокси
        await self.send_stats(track['id'], listen_time, track['duration'], player_id, use_proxy=True)
        
        if success_count > 0:
            logger.info(f"✅ [{play_num}/{total}] Прослушивание завершено! (отправлено {success_count} статусов)")
            return True
        else:
            logger.warning(f"⚠️ [{play_num}/{total}] Статистика не отправлена")
            return False