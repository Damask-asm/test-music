# VK Music Bot

Python-бот для автоматизированного запуска прослушиваний трека VK Music через Camoufox anti-detect browser. Проект использует Playwright-совместимый API Camoufox, поддерживает fingerprint-rotation, humanized mouse movement, GeoIP-настройку под прокси и запуск в Docker.

> Используйте проект только в рамках правил платформы и с учетом ограничений сервисов, с которыми он взаимодействует.

## Возможности

- открывает страницу трека VK Music через Camoufox;
- получает базовую информацию о треке: исполнитель, название, длительность;
- запускает заданное количество прослушиваний;
- использует Camoufox fingerprint injection вместо обычного Chrome WebDriver;
- поддерживает humanize-режим движения мыши;
- может подстраивать geolocation, timezone и locale под прокси через `geoip`;
- поддерживает список прокси;
- запускается локально или через Docker Compose.

## Структура проекта

```text
.
├── bot/
│   ├── main.py          # точка входа
│   ├── bot_core.py      # Camoufox/Playwright-логика
│   ├── config.py        # настройки из переменных окружения
│   ├── utils.py         # загрузка и разбор прокси
│   ├── proxy.txt        # список прокси, если используется
│   └── logs/            # логи приложения
├── docs/                # проектная документация
├── Dockerfile           # образ с Python и Camoufox
├── docker-compose.yml   # запуск контейнера
├── requirements.txt     # Python-зависимости
└── README.md
```

## Быстрый старт через Docker

1. Создайте файл `.env` в корне проекта:

   ```env
   TRACK_URL=https://vk.com/audio-000000000_000000000
   PLAYS_COUNT=5
   PLAY_DELAY=60
   LISTEN_TIME_MIN=30
   LISTEN_TIME_MAX=60
   CAMOUFOX_HEADLESS=virtual
   CAMOUFOX_HUMANIZE=true
   CAMOUFOX_GEOIP=true
   CAMOUFOX_BLOCK_WEBRTC=true
   ```

2. Соберите образ:

   ```bash
   docker-compose build
   ```

3. Запустите бота:

   ```bash
   docker-compose up
   ```

## Локальный запуск

Для локального запуска нужен Python 3.10+.

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m camoufox fetch
python bot/main.py
```

На Linux/macOS команда активации окружения будет отличаться:

```bash
source venv/bin/activate
```

## Настройки

| Переменная | Обязательна | Значение по умолчанию | Описание |
| --- | --- | --- | --- |
| `TRACK_URL` | да | нет | ссылка на трек VK Music |
| `PLAYS_COUNT` | нет | `5` | количество запусков прослушивания |
| `PLAY_DELAY` | нет | `60` | базовая пауза между прослушиваниями в секундах |
| `LISTEN_TIME_MIN` | нет | `30` | минимальное время прослушивания |
| `LISTEN_TIME_MAX` | нет | `60` | максимальное время прослушивания |
| `CAMOUFOX_HEADLESS` | нет | `false` | `true`, `false` или `virtual` для Linux/Xvfb |
| `CAMOUFOX_HUMANIZE` | нет | `true` | включает humanized mouse movement |
| `CAMOUFOX_GEOIP` | нет | `true` | подбирает geolocation/timezone/locale под IP прокси |
| `CAMOUFOX_BLOCK_WEBRTC` | нет | `true` | блокирует WebRTC |
| `CAMOUFOX_OS` | нет | пусто | ограничивает fingerprint OS: `windows`, `macos` или `linux` |
| `PAGE_TIMEOUT` | нет | `30` | таймаут Playwright-операций в секундах |

Подробнее: [docs/configuration.md](docs/configuration.md).

## Прокси

Файл `proxy.txt` читается относительно рабочей директории запуска. Формат:

```text
http://user:password@host:port
http://host:port
socks5://host:port
```

Одна строка - один прокси. Пустые строки и строки с `#` игнорируются.

## Документация

- [Обзор проекта](docs/project-overview.md)
- [Архитектура](docs/architecture.md)
- [Конфигурация](docs/configuration.md)
- [Запуск и эксплуатация](docs/deployment.md)

