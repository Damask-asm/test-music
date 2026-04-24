# bot_core.py
from __future__ import annotations

try:
    from .config import AppConfig
    from .reporting import JsonlReporter
    from .runner import PlaybackRunner
    from .utils import ProxyPool, ProxyEntry, parse_proxy
except ImportError:
    from config import AppConfig
    from reporting import JsonlReporter
    from runner import PlaybackRunner
    from utils import ProxyPool, ProxyEntry, parse_proxy


class VKMusicBot:
    """Backward-compatible facade around the QA playback runner."""

    def __init__(self, proxies: list[str | ProxyEntry] | None = None, config: AppConfig | None = None):
        self.config = config or AppConfig.from_env()
        self.proxies = [
            proxy if isinstance(proxy, ProxyEntry) else parse_proxy(proxy, index + 1)
            for index, proxy in enumerate(proxies or [])
        ]
        self.runner = PlaybackRunner(
            self.config,
            ProxyPool(self.proxies, self.config.proxy_strategy),
            JsonlReporter(self.config.results_dir, self.config.run_id),
        )

    async def get_track_info(self, track_url: str | None = None):
        if track_url and track_url != self.config.track_url:
            config = self._replace_track_url(track_url)
            return await VKMusicBot(self.proxies, config).get_track_info()
        return await self.runner.get_track_info()

    async def play_track(self, track_url: str | None = None, play_num: int = 1, total: int | None = None):
        if track_url and track_url != self.config.track_url:
            config = self._replace_track_url(track_url)
            return await VKMusicBot(self.proxies, config).play_track(None, play_num, total)
        result = await self.runner.run_once(play_num)
        return result.status == "success"

    def _replace_track_url(self, track_url: str) -> AppConfig:
        return AppConfig(
            **{
                **self.config.__dict__,
                "track_url": track_url,
            }
        )
