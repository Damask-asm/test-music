# config.py
import logging
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

HeadlessMode = bool | Literal["virtual"]
ProxyStrategy = Literal["none", "random", "round_robin"]
DEFAULT_BOT_TRAFFIC_HEADER = "X-Bot-Traffic"
DEFAULT_BOT_TRAFFIC_VALUE = "true"
DEFAULT_BOT_PURPOSE_HEADER = "X-Bot-Purpose"
DEFAULT_BOT_PRODUCT_HEADER = "X-Bot-Product"
DEFAULT_BOT_RUN_ID_HEADER = "X-Bot-Run-Id"
DEFAULT_BOT_SESSION_ID_HEADER = "X-Bot-Session-Id"


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int_env(name: str, default: int, minimum: int | None = None) -> int:
    raw = os.getenv(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be >= {minimum}, got {value}")
    return value


def _parse_headless(value: str) -> HeadlessMode:
    normalized = value.strip().lower()
    if normalized == "virtual":
        return "virtual"
    return normalized in {"1", "true", "yes", "on"}


def _proxy_file_default() -> str:
    if Path("proxy.txt").exists():
        return "proxy.txt"
    if Path("bot/proxy.txt").exists():
        return "bot/proxy.txt"
    return "proxy.txt"


def _string_env(name: str, default: str) -> str:
    return os.getenv(name, default).strip() or default


@dataclass(frozen=True)
class AppConfig:
    track_url: str
    plays_count: int
    play_delay: int
    listen_time_min: int
    listen_time_max: int
    concurrency: int
    proxy_file: Path
    proxy_strategy: ProxyStrategy
    results_dir: Path
    run_id: str
    bot_traffic_header: str
    bot_traffic_value: str
    bot_purpose_header: str
    bot_purpose: str
    bot_product_header: str
    bot_product: str
    bot_run_id_header: str
    bot_session_id_header: str
    camoufox_headless: HeadlessMode
    camoufox_humanize: bool
    camoufox_geoip: bool
    camoufox_block_webrtc: bool
    camoufox_os: str
    page_timeout: int
    fail_on_playback_error: bool

    @classmethod
    def from_env(cls) -> "AppConfig":
        strategy = os.getenv("PROXY_STRATEGY", "random").strip().lower()
        if strategy not in {"none", "random", "round_robin"}:
            raise ValueError("PROXY_STRATEGY must be one of: none, random, round_robin")

        listen_time_min = _int_env("LISTEN_TIME_MIN", 30, minimum=0)
        listen_time_max = _int_env("LISTEN_TIME_MAX", 60, minimum=0)
        if listen_time_max < listen_time_min:
            raise ValueError("LISTEN_TIME_MAX must be >= LISTEN_TIME_MIN")

        return cls(
            track_url=os.getenv("TRACK_URL", "").strip(),
            plays_count=_int_env("PLAYS_COUNT", 5, minimum=1),
            play_delay=_int_env("PLAY_DELAY", 60, minimum=0),
            listen_time_min=listen_time_min,
            listen_time_max=listen_time_max,
            concurrency=_int_env("CONCURRENCY", 1, minimum=1),
            proxy_file=Path(os.getenv("PROXY_FILE", _proxy_file_default())),
            proxy_strategy=strategy,  # type: ignore[arg-type]
            results_dir=Path(os.getenv("RESULTS_DIR", "reports")),
            run_id=os.getenv("RUN_ID", "").strip() or str(uuid.uuid4()),
            bot_traffic_header=_string_env("BOT_TRAFFIC_HEADER", DEFAULT_BOT_TRAFFIC_HEADER),
            bot_traffic_value=_string_env("BOT_TRAFFIC_VALUE", DEFAULT_BOT_TRAFFIC_VALUE),
            bot_purpose_header=_string_env("BOT_PURPOSE_HEADER", DEFAULT_BOT_PURPOSE_HEADER),
            bot_purpose=_string_env("BOT_PURPOSE", "qa-playback-test"),
            bot_product_header=_string_env("BOT_PRODUCT_HEADER", DEFAULT_BOT_PRODUCT_HEADER),
            bot_product=_string_env("BOT_PRODUCT", "vk-music-playback-runner"),
            bot_run_id_header=_string_env("BOT_RUN_ID_HEADER", DEFAULT_BOT_RUN_ID_HEADER),
            bot_session_id_header=_string_env("BOT_SESSION_ID_HEADER", DEFAULT_BOT_SESSION_ID_HEADER),
            camoufox_headless=_parse_headless(os.getenv("CAMOUFOX_HEADLESS", os.getenv("HEADLESS", "false"))),
            camoufox_humanize=_bool_env("CAMOUFOX_HUMANIZE", True),
            camoufox_geoip=_bool_env("CAMOUFOX_GEOIP", True),
            camoufox_block_webrtc=_bool_env("CAMOUFOX_BLOCK_WEBRTC", True),
            camoufox_os=os.getenv("CAMOUFOX_OS", "").strip(),
            page_timeout=_int_env("PAGE_TIMEOUT", 30, minimum=1),
            fail_on_playback_error=_bool_env("FAIL_ON_PLAYBACK_ERROR", False),
        )

    @property
    def bot_headers(self) -> dict[str, str]:
        return {
            self.bot_traffic_header: self.bot_traffic_value,
            self.bot_purpose_header: self.bot_purpose,
            self.bot_product_header: self.bot_product,
            self.bot_run_id_header: self.run_id,
        }


class Settings:
    _config = AppConfig.from_env()

    TRACK_URL = _config.track_url
    PLAYS_COUNT = _config.plays_count
    PLAY_DELAY = _config.play_delay
    LISTEN_TIME_MIN = _config.listen_time_min
    LISTEN_TIME_MAX = _config.listen_time_max
    PROXY_FILE = _config.proxy_file
    CAMOUFOX_HEADLESS = _config.camoufox_headless
    CAMOUFOX_HUMANIZE = _config.camoufox_humanize
    CAMOUFOX_GEOIP = _config.camoufox_geoip
    CAMOUFOX_BLOCK_WEBRTC = _config.camoufox_block_webrtc
    CAMOUFOX_OS = _config.camoufox_os
    PAGE_TIMEOUT = _config.page_timeout


def load_config() -> AppConfig:
    return AppConfig.from_env()


def validate_config(config: AppConfig) -> None:
    if not config.track_url:
        raise ValueError("TRACK_URL is required in .env")
    if not config.track_url.startswith(("http://", "https://")):
        raise ValueError("TRACK_URL must be an http/https URL")


def validate_env() -> None:
    validate_config(AppConfig.from_env())
