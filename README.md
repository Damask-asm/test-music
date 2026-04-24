# VK Music Playback QA Runner

QA-инструмент для проверки открытия и воспроизведения трека VK Music через Camoufox. Каждый запуск явно помечает HTTP-трафик bot headers, чтобы тестовые сессии не маскировались под обычных пользователей.

## Что делает проект

- открывает заданный `TRACK_URL`;
- запускает воспроизведение через Camoufox/Playwright;
- проверяет наличие HTML audio и состояние воспроизведения;
- поддерживает прокси как тестовые сетевые окружения;
- меняет браузерный отпечаток через отдельные Camoufox-сессии;
- пишет JSONL-отчет по каждой сессии;
- всегда отправляет bot headers:
  - `X-Bot-Traffic: true`
  - `X-Bot-Purpose: qa-playback-test`
  - `X-Bot-Product: vk-music-playback-runner`
  - `X-Bot-Run-Id: <run_id>`
  - `X-Bot-Session-Id: <session_id>`

## Быстрый старт

```bash
pip install -r requirements.txt
python -m camoufox fetch
python -m bot check-config
python -m bot run
```

Docker:

```bash
docker-compose build
docker-compose up
```

## CLI

```bash
python -m bot run
python -m bot check-config
python -m bot validate-proxies
```

Если команда не указана, используется `run`.

## Основные настройки

```env
TRACK_URL=https://vk.com/audio-000000000_000000000
PLAYS_COUNT=5
PLAY_DELAY=60
LISTEN_TIME_MIN=30
LISTEN_TIME_MAX=60
CONCURRENCY=1
PROXY_FILE=bot/proxy.txt
PROXY_STRATEGY=random
RESULTS_DIR=reports
BOT_TRAFFIC_HEADER=X-Bot-Traffic
BOT_TRAFFIC_VALUE=true
BOT_PURPOSE_HEADER=X-Bot-Purpose
BOT_PURPOSE=qa-playback-test
BOT_PRODUCT_HEADER=X-Bot-Product
BOT_PRODUCT=vk-music-playback-runner
BOT_RUN_ID_HEADER=X-Bot-Run-Id
BOT_SESSION_ID_HEADER=X-Bot-Session-Id
CAMOUFOX_HEADLESS=false
CAMOUFOX_HUMANIZE=true
CAMOUFOX_GEOIP=true
CAMOUFOX_BLOCK_WEBRTC=true
PAGE_TIMEOUT=30
```

`PROXY_STRATEGY`: `none`, `random`, `round_robin`.

Прокси задаются в формате `http://user:password@host:port`, `http://host:port`, `host:port` или `socks5://host:port`.

Bot headers полностью задаются через env-переменные `BOT_*_HEADER` и соответствующие значения. По умолчанию сохраняется явная маркировка QA/bot-трафика.

## Отчеты

Результаты пишутся в `reports/<run_id>.jsonl`. Каждая строка содержит `run_id`, `session_id`, `track_url`, proxy info, время запуска/завершения, статус, ошибку и сведения о треке.

## Документация

- [Обзор проекта](docs/project-overview.md)
- [Архитектура](docs/architecture.md)
- [Конфигурация](docs/configuration.md)
- [Запуск и эксплуатация](docs/deployment.md)
