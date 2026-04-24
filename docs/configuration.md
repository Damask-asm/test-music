# Конфигурация

Настройки проекта задаются через переменные окружения. При локальном запуске они обычно хранятся в файле `.env` в корне проекта.

## Пример `.env`

```env
TRACK_URL=https://vk.com/audio-000000000_000000000
PLAYS_COUNT=5
PLAY_DELAY=60
LISTEN_TIME_MIN=30
LISTEN_TIME_MAX=60
CAMOUFOX_HEADLESS=false
CAMOUFOX_HUMANIZE=true
CAMOUFOX_GEOIP=true
CAMOUFOX_BLOCK_WEBRTC=true
CAMOUFOX_OS=
PAGE_TIMEOUT=30
```

## Переменные окружения

| Переменная | Тип | По умолчанию | Описание |
| --- | --- | --- | --- |
| `TRACK_URL` | string | нет | URL трека VK Music. Обязательная переменная. |
| `PLAYS_COUNT` | int | `5` | Количество прослушиваний. |
| `PLAY_DELAY` | int | `60` | Базовая задержка между прослушиваниями в секундах. В коде к ней добавляется случайное смещение от `-10` до `30` секунд. |
| `LISTEN_TIME_MIN` | int | `30` | Нижняя граница случайной длительности прослушивания. |
| `LISTEN_TIME_MAX` | int | `60` | Верхняя граница случайной длительности прослушивания. |
| `CAMOUFOX_HEADLESS` | bool/string | `false` | `true`, `false` или `virtual`. Для Docker/Linux рекомендуется `virtual`. |
| `CAMOUFOX_HUMANIZE` | bool | `true` | Включает humanized mouse movement в Camoufox. |
| `CAMOUFOX_GEOIP` | bool | `true` | При наличии прокси включает GeoIP-подстройку geolocation, timezone и locale. |
| `CAMOUFOX_BLOCK_WEBRTC` | bool | `true` | Блокирует WebRTC. |
| `CAMOUFOX_OS` | string | пусто | Ограничивает OS для fingerprint generation: `windows`, `macos` или `linux`. |
| `PAGE_TIMEOUT` | int | `30` | Таймаут Playwright-операций в секундах. |

## Прокси

Список прокси читается из файла, заданного в `Settings.PROXY_FILE`. Сейчас это:

```python
PROXY_FILE = Path("proxy.txt")
```

Формат файла:

```text
http://user:password@host:port
http://host:port
socks5://host:port
```

Одна строка - один прокси. Пустые строки и строки, начинающиеся с `#`, игнорируются.

Код преобразует URL прокси в формат Playwright:

```python
{
    "server": "http://host:port",
    "username": "user",
    "password": "password"
}
```

## Установка Camoufox

После установки Python-зависимостей нужно скачать браузер:

```bash
python -m camoufox fetch
```

В Docker это выполняется на этапе сборки образа.

