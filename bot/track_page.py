# track_page.py
from __future__ import annotations

import re

from playwright.async_api import TimeoutError as PlaywrightTimeoutError

try:
    from .config import logger
except ImportError:
    from config import logger


class TrackPage:
    def __init__(self, page):
        self.page = page

    async def open(self, track_url: str) -> None:
        await self.page.goto(track_url, wait_until="domcontentloaded")
        await self.page.wait_for_timeout(3000)

    async def get_track_info(self) -> dict:
        title = await self._first_text(
            [
                '[data-testid="AudioAudioPage_Title"]',
                "h1",
            ]
        )
        artist = await self._first_text(
            [
                '[data-testid="MusicAudio_Author"] a',
                '[data-testid="MusicAudio_Author"]',
            ]
        )
        duration_text = await self._first_text(
            [
                ".audio_page__duration",
                '[data-testid="AudioDuration"]',
            ],
            timeout=3000,
        )

        track_id = "unknown"
        match = re.search(r"audio(-?\d+_\d+)", self.page.url)
        if match:
            track_id = match.group(1)

        return {
            "id": track_id,
            "artist": artist or "Unknown",
            "title": title or "Unknown",
            "duration": self._duration_to_seconds(duration_text or ""),
        }

    async def click_play(self) -> bool:
        selectors = [
            '[data-testid="MusicAudio_TogglePlaying"]',
            'button[aria-label="Слушать"]',
            'button[aria-label="Play"]',
            ".audio_page__play_button",
        ]

        for selector in selectors:
            locator = self.page.locator(selector).first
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

    async def is_playing(self) -> bool:
        try:
            return bool(
                await self.page.evaluate(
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

    async def _first_text(self, selectors: list[str], timeout: int = 10000) -> str | None:
        for selector in selectors:
            locator = self.page.locator(selector).first
            try:
                await locator.wait_for(state="visible", timeout=timeout)
                text = (await locator.inner_text(timeout=timeout)).strip()
                if text:
                    return text
            except PlaywrightTimeoutError:
                continue
            except Exception:
                continue
        return None

    @staticmethod
    def _duration_to_seconds(value: str) -> int:
        try:
            parts = [int(part) for part in value.strip().split(":") if part]
            if len(parts) == 2:
                return parts[0] * 60 + parts[1]
            if len(parts) == 3:
                return parts[0] * 3600 + parts[1] * 60 + parts[2]
        except ValueError:
            pass
        return 180
