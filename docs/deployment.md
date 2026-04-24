# Запуск и эксплуатация

## Запуск через Docker Compose

Docker - основной способ запуска проекта, потому что образ сам устанавливает системные библиотеки, Python-зависимости и скачивает Camoufox.

```bash
docker-compose build
docker-compose up
```

Для запуска в фоне:

```bash
docker-compose up -d
```

Для остановки:

```bash
docker-compose down
```

## Локальный запуск

Требования:

- Python 3.10 или новее;
- зависимости из `requirements.txt`;
- скачанный Camoufox browser.

Команды для Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m camoufox fetch
python bot/main.py
```

Если выполнение PowerShell-скриптов запрещено, можно активировать окружение через `cmd`:

```bat
venv\Scripts\activate.bat
```

## Headless-режим

Camoufox поддерживает:

- `CAMOUFOX_HEADLESS=false` - обычное окно браузера;
- `CAMOUFOX_HEADLESS=true` - headless-режим;
- `CAMOUFOX_HEADLESS=virtual` - виртуальный дисплей Xvfb на Linux.

Для Docker в `docker-compose.yml` используется `CAMOUFOX_HEADLESS=virtual`.

## Логи

Логгер настроен в `bot/config.py` через `logging.basicConfig` и пишет сообщения в стандартный вывод. При запуске через Docker логи доступны командой:

```bash
docker-compose logs -f bot
```

В проекте также есть директория `bot/logs`, но текущая настройка логгера не записывает туда файл автоматически.

## Частые проблемы

### Не задан `TRACK_URL`

Причина: в `.env` отсутствует ссылка на трек.

Решение:

```env
TRACK_URL=https://vk.com/audio-000000000_000000000
```

### Camoufox browser не скачан

Причина: зависимости установлены, но команда `python -m camoufox fetch` не выполнена.

Решение:

```bash
python -m camoufox fetch
```

### Прокси не загружаются

Причина: файл `proxy.txt` находится не в рабочей директории процесса.

Решение: положите `proxy.txt` в директорию, из которой запускается команда, или измените `PROXY_FILE` в `bot/config.py`.

### Кнопка воспроизведения не нажимается

Причина: VK изменил HTML-разметку или селекторы.

Решение: обновите список CSS-селекторов в методе `_click_play_button()` в `bot/bot_core.py`.

