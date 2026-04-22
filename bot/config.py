# config.py
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class Settings:
    TRACK_URL = os.getenv("TRACK_URL", "")
    PLAYS_COUNT = int(os.getenv("PLAYS_COUNT", "5"))
    PLAY_DELAY = int(os.getenv("PLAY_DELAY", "60"))
    LISTEN_TIME_MIN = int(os.getenv("LISTEN_TIME_MIN", "30"))
    LISTEN_TIME_MAX = int(os.getenv("LISTEN_TIME_MAX", "60"))
    PROXY_FILE = Path("proxy.txt")
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"

def validate_env():
    if not Settings.TRACK_URL:
        raise ValueError("❌ Укажите TRACK_URL в .env файле")