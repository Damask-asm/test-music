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


def _parse_camoufox_headless(value: str):
    normalized = value.lower()
    if normalized == "virtual":
        return "virtual"
    return normalized == "true"


class Settings:
    TRACK_URL = os.getenv("TRACK_URL", "")
    PLAYS_COUNT = int(os.getenv("PLAYS_COUNT", "5"))
    PLAY_DELAY = int(os.getenv("PLAY_DELAY", "60"))
    LISTEN_TIME_MIN = int(os.getenv("LISTEN_TIME_MIN", "30"))
    LISTEN_TIME_MAX = int(os.getenv("LISTEN_TIME_MAX", "60"))
    PROXY_FILE = Path("proxy.txt")
    CAMOUFOX_HEADLESS = _parse_camoufox_headless(os.getenv("CAMOUFOX_HEADLESS", os.getenv("HEADLESS", "false")))
    CAMOUFOX_HUMANIZE = os.getenv("CAMOUFOX_HUMANIZE", "true").lower() == "true"
    CAMOUFOX_GEOIP = os.getenv("CAMOUFOX_GEOIP", "true").lower() == "true"
    CAMOUFOX_BLOCK_WEBRTC = os.getenv("CAMOUFOX_BLOCK_WEBRTC", "true").lower() == "true"
    CAMOUFOX_OS = os.getenv("CAMOUFOX_OS", "")
    PAGE_TIMEOUT = int(os.getenv("PAGE_TIMEOUT", "30"))

def validate_env():
    if not Settings.TRACK_URL:
        raise ValueError("❌ Укажите TRACK_URL в .env файле")
