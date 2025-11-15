# 1. Используем официальный легкий образ Python
FROM python:3.10-slim

# 2. Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# 3. Устанавливаем зависимости
# Сначала копируем только requirements, чтобы использовать кэш Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Копируем код бота и фон для графиков
COPY bot.py .
COPY Background.png .


CMD ["python", "bot.py"]