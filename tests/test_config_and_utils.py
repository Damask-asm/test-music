import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from bot.config import AppConfig
from bot.track_page import TrackPage
from bot.utils import ProxyPool, load_proxies, parse_proxy


def make_config(**overrides):
    values = {
        "track_url": "https://vk.com/audio-1_1",
        "plays_count": 1,
        "play_delay": 0,
        "listen_time_min": 1,
        "listen_time_max": 1,
        "concurrency": 1,
        "proxy_file": Path("proxy.txt"),
        "proxy_strategy": "random",
        "results_dir": Path("reports"),
        "run_id": "run-1",
        "bot_traffic_header": "X-Bot-Traffic",
        "bot_traffic_value": "true",
        "bot_purpose_header": "X-Bot-Purpose",
        "bot_purpose": "qa-playback-test",
        "bot_product_header": "X-Bot-Product",
        "bot_product": "vk-music-playback-runner",
        "bot_run_id_header": "X-Bot-Run-Id",
        "bot_session_id_header": "X-Bot-Session-Id",
        "camoufox_headless": False,
        "camoufox_humanize": True,
        "camoufox_geoip": True,
        "camoufox_block_webrtc": True,
        "camoufox_os": "",
        "page_timeout": 30,
        "fail_on_playback_error": False,
    }
    values.update(overrides)
    return AppConfig(**values)


class ConfigAndUtilsTest(unittest.TestCase):
    def test_bot_headers_are_always_present(self):
        config = make_config()

        self.assertEqual(config.bot_headers["X-Bot-Traffic"], "true")
        self.assertEqual(config.bot_headers["X-Bot-Purpose"], "qa-playback-test")
        self.assertEqual(config.bot_headers["X-Bot-Product"], "vk-music-playback-runner")
        self.assertEqual(config.bot_headers["X-Bot-Run-Id"], "run-1")

    def test_bot_header_names_can_be_configured(self):
        config = make_config(
            bot_traffic_header="X-QA-Traffic",
            bot_traffic_value="bot",
            bot_purpose_header="X-QA-Purpose",
            bot_product_header="X-QA-Product",
            bot_run_id_header="X-QA-Run",
            bot_session_id_header="X-QA-Session",
        )

        self.assertEqual(config.bot_headers["X-QA-Traffic"], "bot")
        self.assertEqual(config.bot_headers["X-QA-Purpose"], "qa-playback-test")
        self.assertEqual(config.bot_headers["X-QA-Product"], "vk-music-playback-runner")
        self.assertEqual(config.bot_headers["X-QA-Run"], "run-1")
        self.assertEqual(config.bot_session_id_header, "X-QA-Session")

    def test_parse_proxy_with_credentials(self):
        proxy = parse_proxy("http://user:pass@example.com:8080", index=3)

        self.assertEqual(proxy.proxy_id, "proxy-3")
        self.assertEqual(proxy.server, "http://example.com:8080")
        self.assertEqual(proxy.to_playwright()["username"], "user")
        self.assertEqual(proxy.to_playwright()["password"], "pass")

    def test_parse_proxy_without_scheme_defaults_to_http(self):
        proxy = parse_proxy("example.com:8080", index=1)

        self.assertEqual(proxy.server, "http://example.com:8080")

    def test_round_robin_proxy_pool(self):
        proxies = [
            parse_proxy("http://one.example:8080", index=1),
            parse_proxy("http://two.example:8080", index=2),
        ]
        pool = ProxyPool(proxies, "round_robin")

        self.assertEqual(pool.next().proxy_id, "proxy-1")
        self.assertEqual(pool.next().proxy_id, "proxy-2")
        self.assertEqual(pool.next().proxy_id, "proxy-1")

    def test_load_proxies_ignores_blank_lines_and_comments(self):
        with TemporaryDirectory() as tmp:
            proxy_file = Path(tmp) / "proxy.txt"
            proxy_file.write_text(
                "# comment\n\nhttp://one.example:8080\ntwo.example:1080\n",
                encoding="utf-8",
            )

            proxies = load_proxies(proxy_file)

        self.assertEqual(len(proxies), 2)
        self.assertEqual(proxies[0].server, "http://one.example:8080")
        self.assertEqual(proxies[1].server, "http://two.example:1080")

    def test_duration_to_seconds(self):
        self.assertEqual(TrackPage._duration_to_seconds("03:15"), 195)
        self.assertEqual(TrackPage._duration_to_seconds("01:02:03"), 3723)
        self.assertEqual(TrackPage._duration_to_seconds("bad"), 180)


if __name__ == "__main__":
    unittest.main()
