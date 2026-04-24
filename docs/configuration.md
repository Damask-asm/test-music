# Конфигурация

Настройки читаются из `.env`.

| Переменная | По умолчанию | Описание |
| --- | --- | --- |
| `TRACK_URL` | нет | URL трека, обязательна |
| `PLAYS_COUNT` | `5` | количество QA-сессий |
| `PLAY_DELAY` | `60` | базовая задержка между сессиями |
| `LISTEN_TIME_MIN` | `30` | минимальная длительность прослушивания |
| `LISTEN_TIME_MAX` | `60` | максимальная длительность прослушивания |
| `CONCURRENCY` | `1` | параллельные сессии |
| `PROXY_FILE` | `proxy.txt` или `bot/proxy.txt` | файл прокси |
| `PROXY_STRATEGY` | `random` | `none`, `random`, `round_robin` |
| `RESULTS_DIR` | `reports` | папка JSONL-отчетов |
| `RUN_ID` | auto UUID | идентификатор запуска |
| `BOT_TRAFFIC_HEADER` | `X-Bot-Traffic` | имя header для bot traffic flag |
| `BOT_TRAFFIC_VALUE` | `true` | значение bot traffic flag |
| `BOT_PURPOSE_HEADER` | `X-Bot-Purpose` | имя header для назначения запуска |
| `BOT_PURPOSE` | `qa-playback-test` | значение header `X-Bot-Purpose` |
| `BOT_PRODUCT_HEADER` | `X-Bot-Product` | имя header для продукта |
| `BOT_PRODUCT` | `vk-music-playback-runner` | значение header `X-Bot-Product` |
| `BOT_RUN_ID_HEADER` | `X-Bot-Run-Id` | имя header для `run_id` |
| `BOT_SESSION_ID_HEADER` | `X-Bot-Session-Id` | имя header для `session_id` |
| `CAMOUFOX_HEADLESS` | `false` | `true`, `false` или `virtual` |
| `CAMOUFOX_HUMANIZE` | `true` | humanized mouse movement |
| `CAMOUFOX_GEOIP` | `true` | GeoIP-подстройка при прокси |
| `CAMOUFOX_BLOCK_WEBRTC` | `true` | блокировка WebRTC |
| `CAMOUFOX_OS` | пусто | `windows`, `macos`, `linux` |
| `PAGE_TIMEOUT` | `30` | таймаут Playwright-операций |
| `FAIL_ON_PLAYBACK_ERROR` | `false` | ненулевой exit code при failed-сессиях |

## Прокси

Формат `proxy.txt`:

```text
http://user:password@host:port
http://host:port
host:port
socks5://host:port
```

Пустые строки и строки с `#` игнорируются. Формат `host:port` считается HTTP-прокси. При обычном `run` невалидные строки пропускаются с warning, а `validate-proxies` возвращает ошибку.
