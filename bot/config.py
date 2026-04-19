import os
import logging
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# --- Настройка логирования ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- Параметры приложения ---
class Settings:
    ACCESS_TOKEN = os.getenv("VK_ACCESS_TOKEN")
    USER_ID = os.getenv("VK_USER_ID")
    TRACK_URL = os.getenv("TRACK_URL")
    PLAYS_COUNT = int(os.getenv("PLAYS_COUNT", "3"))
    PLAY_DELAY = int(os.getenv("PLAY_DELAY", "60"))
    
    # Путь к файлу прокси
    PROXY_FILE = Path("proxy.txt")

# --- Константы ---
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
]

def validate_env():
    if not Settings.ACCESS_TOKEN or not Settings.USER_ID or not Settings.TRACK_URL:
        raise ValueError("❌ Ошибка: Проверьте .env файл. Необходимы VK_ACCESS_TOKEN, VK_USER_ID, TRACK_URL")