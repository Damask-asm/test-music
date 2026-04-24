# reporting.py
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path


def utc_now_iso() -> str:
    return datetime.now(UTC).isoformat()


@dataclass
class PlaybackResult:
    run_id: str
    session_id: str
    track_url: str
    proxy_id: str | None
    proxy_server: str | None
    started_at: str
    finished_at: str
    duration_requested: int
    duration_actual: float
    play_clicked: bool
    audio_playing_detected: bool
    status: str
    error: str | None
    track_info: dict


class JsonlReporter:
    def __init__(self, results_dir: Path, run_id: str):
        self.results_dir = results_dir
        self.run_id = run_id
        self.path = results_dir / f"{run_id}.jsonl"

    def prepare(self) -> None:
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def write(self, result: PlaybackResult) -> None:
        self.prepare()
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(result), ensure_ascii=False) + "\n")
