# Архитектура

Проект разделен на небольшие компоненты:

- `bot.config` - типизированная конфигурация из `.env`.
- `bot.utils` - загрузка прокси, `ProxyEntry`, `ProxyPool`.
- `bot.browser` - сбор опций Camoufox и создание страниц с обязательными bot headers.
- `bot.track_page` - работа со страницей трека: открыть, прочитать метаданные, нажать play, проверить audio.
- `bot.runner` - orchestration QA-сессий, задержки, concurrency, запись результатов.
- `bot.reporting` - JSONL-отчет.
- `bot.main` - CLI-команды.

## Поток данных

```text
CLI
  -> AppConfig.from_env()
  -> load_proxies()
  -> ProxyPool
  -> PlaybackRunner
       -> BrowserSessionFactory.launch()
       -> BrowserSessionFactory.new_page(headers)
       -> TrackPage.open()
       -> TrackPage.click_play()
       -> JsonlReporter.write()
```

## Headers

Headers обязательны и формируются на уровне `BrowserSessionFactory`. Имена и значения берутся из `.env`:

```text
X-Bot-Traffic: true
X-Bot-Purpose: qa-playback-test
X-Bot-Product: vk-music-playback-runner
X-Bot-Run-Id: <run_id>
X-Bot-Session-Id: <session_id>
```
