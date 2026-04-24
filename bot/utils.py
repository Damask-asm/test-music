# utils.py
import random
from urllib.parse import urlparse

from config import Settings, logger


def load_proxies() -> list[str]:
    proxies: list[str] = []

    if not Settings.PROXY_FILE.exists():
        logger.warning("Proxy file %s was not found", Settings.PROXY_FILE)
        return proxies

    try:
        with open(Settings.PROXY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    proxies.append(line)

        logger.info("Loaded proxies: %s", len(proxies))
        return proxies
    except Exception as e:
        logger.error("Failed to load proxies: %s", e)
        return []


def get_random_proxy(proxy_list: list[str]) -> str | None:
    if proxy_list:
        return random.choice(proxy_list)
    return None


def parse_proxy(proxy: str) -> dict[str, str]:
    parsed = urlparse(proxy)

    if not parsed.scheme or not parsed.hostname or not parsed.port:
        return {"server": proxy}

    proxy_config = {
        "server": f"{parsed.scheme}://{parsed.hostname}:{parsed.port}",
    }

    if parsed.username:
        proxy_config["username"] = parsed.username
    if parsed.password:
        proxy_config["password"] = parsed.password

    return proxy_config
