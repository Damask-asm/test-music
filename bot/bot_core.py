# bot_core.py
import asyncio
import random
from typing import Any

from camoufox.async_api import AsyncCamoufox
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from config import Settings, logger
from utils import parse_proxy


class VKMusicBot:
    def __init__(self, proxies: list[str] | None = None):
        self.proxies = proxies if proxies is not None else []

    def _build_browser_options(self, proxy: str | None = None) -> dict[str, Any]:
        options: dict[str, Any] = {
            "headless": Settings.CAMOUFOX_HEADLESS,
            "humanize": Settings.CAMOUFOX_HUMANIZE,
            "block_webrtc": Settings.CAMOUFOX_BLOCK_WEBRTC,
        }

        if Settings.CAMOUFOX_OS:
            options["os"] = Settings.CAMOUFOX_OS

        if proxy:
            proxy_config = parse_proxy(proxy)
            options["proxy"] = proxy_config
            if Settings.CAMOUFOX_GEOIP:
                options["geoip"] = True
            logger.info("Using proxy: %s", proxy_config["server"])

        return options

    async def _new_page(self, browser):
        page = await browser.new_page()
        page.set_default_timeout(Settings.PAGE_TIMEOUT * 1000)
        page.set_default_navigation_timeout(Settings.PAGE_TIMEOUT * 1000)
        return page

    async def _get_track_info_from_page(self, page):
        await page.wait_for_timeout(3000)

        title = await self._first_text(
            page,
            [
                '[data-testid="AudioAudioPage_Title"]',
                "h1",
            ],
        )

        artist = await self._first_text(
            page,
            [
                '[data-testid="MusicAudio_Author"] a',
                '[data-testid="MusicAudio_Author"]',
            ],
        )

        duration = 180
        duration_text = await self._first_text(
            page,
            [
                ".audio_page__duration",
                '[data-testid="AudioDuration"]',
            ],
            timeout=3000,
        )
        if duration_text:
            duration = self._duration_to_seconds(duration_text)

        track_id = "unknown"
        current_url = page.url
        if "audio" in current_url:
            import re

            match = re.search(r"audio(-?\d+_\d+)", current_url)
            if match:
                track_id = match.group(1)

        return {
            "id": track_id,
            "artist": artist or "Unknown",
            "title": title or "Unknown",
            "duration": duration,
        }

    async def _first_text(self, page, selectors: list[str], timeout: int = 10000) -> str | None:
        for selector in selectors:
            locator = page.locator(selector).first
            try:
                await locator.wait_for(state="visible", timeout=timeout)
                text = await locator.inner_text(timeout=timeout)
                text = text.strip()
                if text:
                    return text
            except PlaywrightTimeoutError:
                continue
            except Exception:
                continue
        return None

    def _duration_to_seconds(self, value: str) -> int:
        try:
            parts = [int(part) for part in value.strip().split(":")]
            if len(parts) == 2:
                return parts[0] * 60 + parts[1]
            if len(parts) == 3:
                return parts[0] * 3600 + parts[1] * 60 + parts[2]
        except ValueError:
            pass
        return 180

    async def _click_play_button(self, page) -> bool:
        selectors = [
            '[data-testid="MusicAudio_TogglePlaying"]',
            'button[aria-label="Слушать"]',
            'button[aria-label="Play"]',
            ".audio_page__play_button",
        ]

        for selector in selectors:
            locator = page.locator(selector).first
            try:
                await locator.wait_for(state="visible", timeout=5000)
                await locator.click(timeout=5000)
                logger.info("Play button clicked")
                return True
            except PlaywrightTimeoutError:
                continue
            except Exception:
                continue

        logger.warning("Play button was not found")
        return False

    async def _is_playing(self, page) -> bool:
        try:
            return bool(
                await page.evaluate(
                    """
                    () => {
                        const audio = document.querySelector('audio');
                        return Boolean(audio && !audio.paused);
                    }
                    """
                )
            )
        except Exception:
            return False

    async def get_track_info(self, track_url: str):
        logger.info("Loading track page")

        try:
            async with AsyncCamoufox(**self._build_browser_options()) as browser:
                page = await self._new_page(browser)
                await page.goto(track_url, wait_until="domcontentloaded")
                track_info = await self._get_track_info_from_page(page)
                logger.info(
                    "Track found: %s - %s",
                    track_info["artist"],
                    track_info["title"],
                )
                return track_info
        except Exception as e:
            logger.error("Failed to get track info: %s", e)
            return None

    async def play_track(self, track_url: str, play_num: int, total: int):
        logger.info("[%s/%s] Starting playback", play_num, total)

        proxy = random.choice(self.proxies) if self.proxies else None

        try:
            async with AsyncCamoufox(**self._build_browser_options(proxy=proxy)) as browser:
                page = await self._new_page(browser)
                await page.goto(track_url, wait_until="domcontentloaded")
                await page.wait_for_timeout(3000)

                track_info = await self._get_track_info_from_page(page)
                if not track_info:
                    logger.error("[%s/%s] Failed to read track info", play_num, total)
                    return False

                logger.info(
                    "[%s/%s] %s - %s",
                    play_num,
                    total,
                    track_info["artist"],
                    track_info["title"],
                )

                if not await self._click_play_button(page):
                    logger.error("[%s/%s] Failed to start playback", play_num, total)
                    return False

                await page.wait_for_timeout(2000)

                listen_time = random.randint(
                    Settings.LISTEN_TIME_MIN,
                    Settings.LISTEN_TIME_MAX,
                )
                listen_time = min(
                    listen_time,
                    track_info["duration"] if track_info["duration"] > 0 else 180,
                )

                logger.info("[%s/%s] Listening for %s sec", play_num, total, listen_time)

                start_time = asyncio.get_running_loop().time()
                while asyncio.get_running_loop().time() - start_time < listen_time:
                    await asyncio.sleep(5)
                    if not await self._is_playing(page):
                        logger.warning("[%s/%s] Track stopped, retrying", play_num, total)
                        await self._click_play_button(page)

                logger.info("[%s/%s] Playback finished", play_num, total)
                return True

        except Exception as e:
            logger.error("[%s/%s] Playback error: %s", play_num, total, e)
            return False
