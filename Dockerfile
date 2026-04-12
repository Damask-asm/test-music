FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY bot_websocket.py .
COPY .env .

# Создание директорий
RUN mkdir -p /app/logs /app/data/sessions

# Запуск
CMD ["python", "-u", "bot_websocket.py"]