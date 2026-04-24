# Запуск и эксплуатация

## Локально

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m camoufox fetch
python -m bot check-config
python -m bot run
```

Для PowerShell с запрещенными скриптами:

```bat
venv\Scripts\activate.bat
```

## Docker

```bash
docker-compose build
docker-compose up
```

В контейнере используется `CAMOUFOX_HEADLESS=virtual`.

## Проверки

```bash
python -m bot check-config
python -m bot validate-proxies
python -m unittest
```

## Отчеты

JSONL-файлы находятся в `reports/`. Для просмотра последнего отчета откройте файл с текущим `run_id`.

Ключевые поля:

- `status`: `success` или `failed`;
- `play_clicked`: удалось ли нажать play;
- `audio_playing_detected`: был ли найден проигрываемый HTML audio;
- `error`: текст ошибки, если сессия завершилась неуспешно.

