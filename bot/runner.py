# runner.py
from __future__ import annotations

import asyncio
import random
import time
import uuid

try:
    from .browser import BrowserSessionFactory
    from .config import AppConfig, logger
    from .reporting import JsonlReporter, PlaybackResult, utc_now_iso
    from .track_page import TrackPage
    from .utils import ProxyPool
except ImportError:
    from browser import BrowserSessionFactory
    from config import AppConfig, logger
    from reporting import JsonlReporter, PlaybackResult, utc_now_iso
    from track_page import TrackPage
    from utils import ProxyPool


class PlaybackRunner:
    def __init__(self, config: AppConfig, proxy_pool: ProxyPool, reporter: JsonlReporter):
        self.config = config
        self.proxy_pool = proxy_pool
        self.reporter = reporter
        self.browser_factory = BrowserSessionFactory(config)
        self._proxy_lock = asyncio.Lock()

    async def get_track_info(self) -> dict | None:
        session_id = str(uuid.uuid4())
        try:
            async with self.browser_factory.launch(None) as browser:
                page = await self.browser_factory.new_page(browser, session_id)
                track_page = TrackPage(page)
                await track_page.open(self.config.track_url)
                return await track_page.get_track_info()
        except Exception as exc:
            logger.error("Failed to get track info: %s", exc)
            return None

    async def run_all(self) -> list[PlaybackResult]:
        self.reporter.prepare()
        semaphore = asyncio.Semaphore(self.config.concurrency)
        tasks = [
            asyncio.create_task(self._run_with_semaphore(semaphore, i + 1))
            for i in range(self.config.plays_count)
        ]
        return await asyncio.gather(*tasks)

    async def _run_with_semaphore(self, semaphore: asyncio.Semaphore, play_num: int) -> PlaybackResult:
        async with semaphore:
            if play_num > 1 and self.config.play_delay:
                delay = self.config.play_delay + random.randint(-10, 30)
                delay = max(0, delay)
                logger.info("[%s/%s] Waiting %s sec", play_num, self.config.plays_count, delay)
                await asyncio.sleep(delay)
            return await self.run_once(play_num)

    async def run_once(self, play_num: int) -> PlaybackResult:
        session_id = str(uuid.uuid4())
        started_at = utc_now_iso()
        started_perf = time.perf_counter()
        proxy = await self._next_proxy()
        track_info: dict = {}
        play_clicked = False
        audio_playing_detected = False
        status = "failed"
        error = None
        duration_requested = random.randint(
            self.config.listen_time_min,
            self.config.listen_time_max,
        )

        try:
            async with self.browser_factory.launch(proxy) as browser:
                page = await self.browser_factory.new_page(browser, session_id)
                track_page = TrackPage(page)
                await track_page.open(self.config.track_url)
                track_info = await track_page.get_track_info()

                if track_info.get("duration", 0) > 0:
                    duration_requested = min(duration_requested, track_info["duration"])

                logger.info(
                    "[%s/%s] %s - %s",
                    play_num,
                    self.config.plays_count,
                    track_info.get("artist", "Unknown"),
                    track_info.get("title", "Unknown"),
                )

                play_clicked = await track_page.click_play()
                if not play_clicked:
                    raise RuntimeError("Play button was not clicked")

                await page.wait_for_timeout(2000)
                audio_playing_detected = await track_page.is_playing()

                await self._listen(track_page, duration_requested, play_num)
                status = "success"

        except Exception as exc:
            error = str(exc)
            logger.error("[%s/%s] Playback error: %s", play_num, self.config.plays_count, exc)

        result = PlaybackResult(
            run_id=self.config.run_id,
            session_id=session_id,
            track_url=self.config.track_url,
            proxy_id=proxy.proxy_id if proxy else None,
            proxy_server=proxy.server if proxy else None,
            started_at=started_at,
            finished_at=utc_now_iso(),
            duration_requested=duration_requested,
            duration_actual=round(time.perf_counter() - started_perf, 3),
            play_clicked=play_clicked,
            audio_playing_detected=audio_playing_detected,
            status=status,
            error=error,
            track_info=track_info,
        )
        self.reporter.write(result)
        return result

    async def _listen(self, track_page: TrackPage, duration: int, play_num: int) -> None:
        start_time = asyncio.get_running_loop().time()
        while asyncio.get_running_loop().time() - start_time < duration:
            await asyncio.sleep(min(5, max(1, duration)))
            if not await track_page.is_playing():
                logger.warning("[%s/%s] Track stopped, retrying", play_num, self.config.plays_count)
                await track_page.click_play()

    async def _next_proxy(self):
        async with self._proxy_lock:
            return self.proxy_pool.next()
