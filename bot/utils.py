# utils.py
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse

try:
    from .config import logger
except ImportError:
    from config import logger


@dataclass(frozen=True)
class ProxyEntry:
    raw: str
    index: int
    server: str
    username: str | None = None
    password: str | None = None

    @property
    def proxy_id(self) -> str:
        return f"proxy-{self.index}"

    def to_playwright(self) -> dict[str, str]:
        value = {"server": self.server}
        if self.username:
            value["username"] = self.username
        if self.password:
            value["password"] = self.password
        return value


def parse_proxy(proxy: str, index: int = 0) -> ProxyEntry:
    if "://" not in proxy and ":" in proxy:
        proxy = f"http://{proxy}"

    parsed = urlparse(proxy)
    if not parsed.scheme or not parsed.hostname or not parsed.port:
        raise ValueError(f"Invalid proxy URL: {proxy!r}")

    return ProxyEntry(
        raw=proxy,
        index=index,
        server=f"{parsed.scheme}://{parsed.hostname}:{parsed.port}",
        username=unquote(parsed.username) if parsed.username else None,
        password=unquote(parsed.password) if parsed.password else None,
    )


def load_proxies(path: Path | None = None, strict: bool = False) -> list[ProxyEntry]:
    try:
        from .config import Settings
    except ImportError:
        from config import Settings

    proxy_file = path or Settings.PROXY_FILE
    if not proxy_file.exists():
        logger.warning("Proxy file %s was not found", proxy_file)
        return []

    proxies: list[ProxyEntry] = []
    with open(proxy_file, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            raw = line.strip()
            if not raw or raw.startswith("#"):
                continue
            try:
                proxies.append(parse_proxy(raw, len(proxies) + 1))
            except ValueError as exc:
                message = f"{proxy_file}:{line_no}: {exc}"
                if strict:
                    raise ValueError(message) from exc
                logger.warning("Skipping invalid proxy: %s", message)

    logger.info("Loaded proxies: %s", len(proxies))
    return proxies


class ProxyPool:
    def __init__(self, proxies: list[ProxyEntry], strategy: str):
        self.proxies = proxies
        self.strategy = strategy
        self._cursor = 0

    def next(self) -> ProxyEntry | None:
        if self.strategy == "none" or not self.proxies:
            return None
        if self.strategy == "random":
            return random.choice(self.proxies)
        if self.strategy == "round_robin":
            proxy = self.proxies[self._cursor % len(self.proxies)]
            self._cursor += 1
            return proxy
        raise ValueError(f"Unsupported proxy strategy: {self.strategy}")


def get_random_proxy(proxy_list: list[ProxyEntry]) -> ProxyEntry | None:
    if proxy_list:
        return random.choice(proxy_list)
    return None
