# bot_core.py
import random
import time
import os
import tempfile
import shutil
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from fake_useragent import UserAgent

from config import logger, Settings

class VKMusicBot:
    def __init__(self, proxies: list = None):
        self.proxies = proxies if proxies is not None else []
        self.ua = UserAgent()
        self.driver = None
        self.temp_dirs = []

    def _create_driver(self, proxy: str = None):
        """Создать драйвер Chrome"""
        chrome_options = Options()
        
        # Критические флаги для Docker
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-setuid-sandbox')
        
        # Флаги для стабильности
        chrome_options.add_argument('--disable-software-rasterizer')
        chrome_options.add_argument('--disable-features=VizDisplayCompositor')
        
        if Settings.HEADLESS:
            chrome_options.add_argument('--headless=new')
            chrome_options.add_argument('--window-size=1920,1080')
        
        # Создаем временную директорию
        temp_dir = tempfile.mkdtemp(prefix='chrome_data_')
        self.temp_dirs.append(temp_dir)
        chrome_options.add_argument(f'--user-data-dir={temp_dir}')
        
        # User-Agent
        chrome_options.add_argument(f'--user-agent={self.ua.random}')
        
        # Анти-детект
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        if proxy:
            chrome_options.add_argument(f'--proxy-server={proxy}')
            logger.info(f"🔄 Используем прокси: {proxy[:50]}...")
        
        # Путь к Chrome
        chrome_bin = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
        if not os.path.exists(chrome_bin):
            chrome_bin = '/usr/bin/chromium-browser'
        
        if os.path.exists(chrome_bin):
            chrome_options.binary_location = chrome_bin
            logger.info(f"📍 Используем Chrome: {chrome_bin}")
        else:
            logger.error(f"❌ Chrome не найден по пути: {chrome_bin}")
            raise Exception("Chrome binary not found")
        
        # Путь к ChromeDriver
        chromedriver_path = os.environ.get('CHROMEDRIVER_PATH', '/usr/local/bin/chromedriver')
        if not os.path.exists(chromedriver_path):
            chromedriver_path = '/usr/bin/chromedriver'
        
        if os.path.exists(chromedriver_path):
            logger.info(f"📍 Используем ChromeDriver: {chromedriver_path}")
            service = Service(executable_path=chromedriver_path)
        else:
            logger.error(f"❌ ChromeDriver не найден по пути: {chromedriver_path}")
            raise Exception("ChromeDriver not found")
        
        try:
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            driver.set_page_load_timeout(30)
            logger.info("✅ Драйвер Chrome успешно создан")
            return driver
        except Exception as e:
            logger.error(f"❌ Ошибка создания драйвера: {e}")
            raise

    def _cleanup_temp_dirs(self):
        for temp_dir in self.temp_dirs:
            try:
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir, ignore_errors=True)
            except:
                pass
        self.temp_dirs = []

    def _get_track_info_from_page(self):
        try:
            time.sleep(3)
            title = "Unknown"
            try:
                title_elem = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="AudioAudioPage_Title"]'))
                )
                title = title_elem.text.strip()
            except:
                try:
                    title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                    title = title_elem.text.strip()
                except:
                    pass
            
            artist = "Unknown"
            try:
                artist_elem = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="MusicAudio_Author"] a')
                artist = artist_elem.text.strip()
            except:
                pass
            
            duration = 180
            try:
                duration_elem = self.driver.find_element(By.CSS_SELECTOR, '.audio_page__duration')
                duration_text = duration_elem.text.strip()
                parts = duration_text.split(':')
                if len(parts) == 2:
                    duration = int(parts[0]) * 60 + int(parts[1])
            except:
                pass
            
            track_id = "unknown"
            current_url = self.driver.current_url
            if 'audio' in current_url:
                import re
                match = re.search(r'audio(-?\d+_\d+)', current_url)
                if match:
                    track_id = match.group(1)
            
            return {
                "id": track_id,
                "artist": artist,
                "title": title,
                "duration": duration
            }
        except Exception as e:
            logger.error(f"Ошибка получения информации: {e}")
            return None
    
    def _click_play_button(self):
        try:
            play_selectors = [
                '[data-testid="MusicAudio_TogglePlaying"]',
                'button[aria-label="Слушать"]',
                '.audio_page__play_button',
            ]
            
            for selector in play_selectors:
                try:
                    play_btn = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    play_btn.click()
                    logger.info("▶️ Кнопка воспроизведения нажата")
                    return True
                except:
                    continue
            
            logger.warning("⚠️ Кнопка воспроизведения не найдена")
            return False
        except Exception as e:
            logger.error(f"Ошибка нажатия кнопки: {e}")
            return False
    
    def _is_playing(self):
        try:
            is_playing = self.driver.execute_script("""
                const audio = document.querySelector('audio');
                return audio && !audio.paused;
            """)
            return is_playing
        except:
            return False
    
    async def get_track_info(self, track_url: str):
        logger.info(f"🌐 Загружаем страницу трека...")
        self.driver = self._create_driver(proxy=None)
        
        try:
            self.driver.get(track_url)
            track_info = self._get_track_info_from_page()
            if track_info:
                logger.info(f"✅ Трек найден: {track_info['artist']} - {track_info['title']}")
            return track_info
        except Exception as e:
            logger.error(f"Ошибка получения информации: {e}")
            return None
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
            self._cleanup_temp_dirs()
    
    async def play_track(self, track_url: str, play_num: int, total: int):
        logger.info(f"🎵 [{play_num}/{total}] Запускаем прослушивание...")
        
        proxy = None
        if self.proxies:
            proxy = random.choice(self.proxies)
        
        self.driver = self._create_driver(proxy=proxy)
        
        try:
            self.driver.get(track_url)
            time.sleep(3)
            
            track_info = self._get_track_info_from_page()
            if not track_info:
                logger.error(f"❌ [{play_num}/{total}] Не удалось получить информацию")
                return False
            
            logger.info(f"📀 [{play_num}/{total}] {track_info['artist']} - {track_info['title']}")
            
            if not self._click_play_button():
                logger.error(f"❌ [{play_num}/{total}] Не удалось запустить воспроизведение")
                return False
            
            time.sleep(2)
            
            listen_time = random.randint(Settings.LISTEN_TIME_MIN, Settings.LISTEN_TIME_MAX)
            listen_time = min(listen_time, track_info['duration'] if track_info['duration'] > 0 else 180)
            
            logger.info(f"⏱️ [{play_num}/{total}] Слушаем {listen_time} сек...")
            
            start_time = time.time()
            while time.time() - start_time < listen_time:
                time.sleep(5)
                if not self._is_playing():
                    logger.warning(f"⚠️ [{play_num}/{total}] Трек остановился")
                    self._click_play_button()
            
            logger.info(f"✅ [{play_num}/{total}] Прослушивание завершено!")
            return True
            
        except Exception as e:
            logger.error(f"❌ [{play_num}/{total}] Ошибка: {e}")
            return False
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
            self._cleanup_temp_dirs()