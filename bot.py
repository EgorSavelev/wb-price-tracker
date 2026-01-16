#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный файл Telegram бота для отслеживания цен на Wildberries
"""
import os
import sys
import logging
from pathlib import Path

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Добавляем путь к проекту
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    """Главная функция запуска бота"""
    print("=" * 60)
    print("🤖 Wildberries Price Tracker Bot")
    print("=" * 60)

    # Проверяем наличие .env файла
    env_file = project_root / ".env"
    if not env_file.exists():
        print("❌ Файл .env не найден!")
        print("Создайте .env из .env.example и настройте токен бота")
        return

    # Предлагаем выбор режима запуска
    print("\n🎯 Выберите режим запуска:")
    print("1. Telegram бот (основной режим)")
    print("2. Консольный трекер")
    print("3. Только парсер (тест)")
    print("4. Выход")

    choice = input("\nВаш выбор (1-4): ").strip()

    if choice == "1":
        from services.telegram_bot import run_bot
        run_bot()
    elif choice == "2":
        from scripts.run_tracker import main as tracker_main
        tracker_main()
    elif choice == "3":
        from services.parser import WBParser
        parser = WBParser()
        parser.test()
    else:
        print("👋 До свидания!")
        sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Бот остановлен")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)