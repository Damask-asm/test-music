# main.py
from __future__ import annotations

import argparse
import asyncio
import sys

try:
    from .config import AppConfig, logger, validate_config
    from .reporting import JsonlReporter
    from .runner import PlaybackRunner
    from .utils import ProxyPool, load_proxies
except ImportError:
    from config import AppConfig, logger, validate_config
    from reporting import JsonlReporter
    from runner import PlaybackRunner
    from utils import ProxyPool, load_proxies


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bot",
        description="QA playback runner with explicit bot traffic headers.",
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("run", help="Run playback QA sessions")
    subparsers.add_parser("check-config", help="Validate environment and print effective config")
    subparsers.add_parser("validate-proxies", help="Validate proxy file format")
    return parser


async def run_command(config: AppConfig) -> int:
    validate_config(config)
    proxies = load_proxies(config.proxy_file)
    proxy_pool = ProxyPool(proxies, config.proxy_strategy)
    reporter = JsonlReporter(config.results_dir, config.run_id)
    runner = PlaybackRunner(config, proxy_pool, reporter)

    print("=" * 60)
    print("VK MUSIC PLAYBACK QA RUNNER")
    print("=" * 60)
    print(f"Run ID: {config.run_id}")
    print(f"Track: {config.track_url}")
    print(f"Sessions: {config.plays_count}")
    print(f"Concurrency: {config.concurrency}")
    print(f"Proxy strategy: {config.proxy_strategy}")
    print(f"Loaded proxies: {len(proxies)}")
    print(f"Results: {reporter.path}")
    print("Bot headers are always enabled:")
    for key, value in config.bot_headers.items():
        print(f"  {key}: {value}")
    print("=" * 60)

    track_info = await runner.get_track_info()
    if track_info:
        print(f"Track info: {track_info['artist']} - {track_info['title']} ({track_info['duration']} sec)")
    else:
        logger.warning("Initial track info check failed; playback sessions will still run")

    results = await runner.run_all()
    failed = [result for result in results if result.status != "success"]
    print("=" * 60)
    print(f"Done. Success: {len(results) - len(failed)}, failed: {len(failed)}")
    print(f"Report: {reporter.path}")

    if failed and config.fail_on_playback_error:
        return 1
    return 0


def check_config_command(config: AppConfig) -> int:
    validate_config(config)
    print("Config OK")
    print(f"Run ID: {config.run_id}")
    print(f"Track URL: {config.track_url}")
    print(f"Plays count: {config.plays_count}")
    print(f"Listen time: {config.listen_time_min}-{config.listen_time_max} sec")
    print(f"Concurrency: {config.concurrency}")
    print(f"Proxy file: {config.proxy_file}")
    print(f"Proxy strategy: {config.proxy_strategy}")
    print(f"Results dir: {config.results_dir}")
    print(f"Camoufox headless: {config.camoufox_headless}")
    print(f"Camoufox humanize: {config.camoufox_humanize}")
    print(f"Camoufox geoip: {config.camoufox_geoip}")
    print("Required bot headers:")
    for key, value in config.bot_headers.items():
        print(f"  {key}: {value}")
    print(f"  {config.bot_session_id_header}: <generated per session>")
    return 0


def validate_proxies_command(config: AppConfig) -> int:
    try:
        proxies = load_proxies(config.proxy_file, strict=True)
        print(f"Proxy file OK: {config.proxy_file}")
        print(f"Valid proxies: {len(proxies)}")
        for proxy in proxies:
            print(f"{proxy.proxy_id}: {proxy.server}")
        return 0
    except ValueError as exc:
        print(f"Proxy file has errors: {exc}")
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    command = args.command or "run"

    try:
        config = AppConfig.from_env()
        if command == "run":
            return asyncio.run(run_command(config))
        if command == "check-config":
            return check_config_command(config)
        if command == "validate-proxies":
            return validate_proxies_command(config)
        parser.print_help()
        return 2
    except Exception as exc:
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
