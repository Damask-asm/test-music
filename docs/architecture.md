# Архитектура

Проект состоит из небольшого набора Python-модулей в директории `bot`.

## Компоненты

### `bot/main.py`

Точка входа приложения. Отвечает за:

- запуск асинхронной функции `main`;
- валидацию настроек;
- загрузку прокси;
- создание экземпляра `VKMusicBot`;
- получение информации о треке;
- цикл прослушиваний с задержками между ними.

### `bot/config.py`

Модуль конфигурации. Загружает `.env` через `python-dotenv`, настраивает логгер и хранит параметры в классе `Settings`.

Ключевые настройки:

- `TRACK_URL`
- `PLAYS_COUNT`
- `PLAY_DELAY`
- `LISTEN_TIME_MIN`
- `LISTEN_TIME_MAX`
- `CAMOUFOX_HEADLESS`
- `CAMOUFOX_HUMANIZE`
- `CAMOUFOX_GEOIP`
- `CAMOUFOX_BLOCK_WEBRTC`
- `CAMOUFOX_OS`
- `PAGE_TIMEOUT`

Функция `validate_env()` проверяет обязательную переменную `TRACK_URL`.

### `bot/bot_core.py`

Основной модуль автоматизации. Класс `VKMusicBot` отвечает за:

- запуск `AsyncCamoufox`;
- сбор опций браузера из настроек;
- подключение прокси;
- включение Camoufox GeoIP при работе с прокси;
- получение информации о треке со страницы;
- нажатие кнопки воспроизведения;
- проверку состояния HTML audio.

Каждое прослушивание создает отдельный экземпляр Camoufox и закрывает его после завершения.

### `bot/utils.py`

Вспомогательный модуль. Содержит:

- `load_proxies()` - чтение списка прокси из файла;
- `get_random_proxy()` - выбор случайного прокси из списка;
- `parse_proxy()` - преобразование строки прокси в словарь Playwright.

## Запуск в Docker

Dockerfile собирает окружение на базе `python:3.10-slim`, устанавливает системные библиотеки для Firefox/Camoufox, ставит Python-зависимости и скачивает браузер командой:

```bash
python -m camoufox fetch
```

`docker-compose.yml` запускает сервис `bot`, включает `CAMOUFOX_HEADLESS=virtual` и Xvfb-зависимости внутри контейнера.

## Жизненный цикл прослушивания

```text
main.py
  -> validate_env()
  -> load_proxies()
  -> VKMusicBot.get_track_info()
       -> AsyncCamoufox(...)
       -> page.goto(TRACK_URL)
       -> _get_track_info_from_page()
  -> цикл PLAYS_COUNT
       -> VKMusicBot.play_track()
            -> выбор прокси
            -> AsyncCamoufox(proxy=..., geoip=True)
            -> page.goto(TRACK_URL)
            -> _get_track_info_from_page()
            -> _click_play_button()
            -> ожидание LISTEN_TIME_MIN..LISTEN_TIME_MAX
```

