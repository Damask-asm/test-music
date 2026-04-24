# browser.py
from __future__ import annotations

from typing import Any

from camoufox.async_api import AsyncCamoufox

try:
    from .config import AppConfig, logger
    from .utils import ProxyEntry
except ImportError:
    from config import AppConfig, logger
    from utils import ProxyEntry


class BrowserSessionFactory:
    def __init__(self, config: AppConfig):
        self.config = config

    def build_options(self, proxy: ProxyEntry | None = None) -> dict[str, Any]:
        options: dict[str, Any] = {
            "headless": self.config.camoufox_headless,
            "humanize": self.config.camoufox_humanize,
            "block_webrtc": self.config.camoufox_block_webrtc,
        }

        if self.config.camoufox_os:
            options["os"] = self.config.camoufox_os

        if proxy:
            options["proxy"] = proxy.to_playwright()
            if self.config.camoufox_geoip:
                options["geoip"] = True
            logger.info("Using proxy %s: %s", proxy.proxy_id, proxy.server)

        return options

    def launch(self, proxy: ProxyEntry | None = None):
        return AsyncCamoufox(**self.build_options(proxy))

    async def new_page(self, browser, session_id: str):
        headers = {
            **self.config.bot_headers,
            self.config.bot_session_id_header: session_id,
        }
        page = await browser.new_page(extra_http_headers=headers)
        page.set_default_timeout(self.config.page_timeout * 1000)
        page.set_default_navigation_timeout(self.config.page_timeout * 1000)
        return page
