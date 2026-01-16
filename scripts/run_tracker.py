# run_tracker.py
"""������ scripts.run_tracker"""
# !/usr/bin/env python3
"""
Основной скрипт запуска трекера цен
"""

import sys
import logging
from pathlib import Path

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/tracker.log'),
        logging.StreamHandler()
    ]
)

# Добавляем корневую директорию в путь Python
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.tracker import PriceTracker


def main():
    print("=" * 50)
    print("WILDBERRIES PRICE TRACKER")
    print("=" * 50)
    print("Отслеживание цен на Wildberries")
    print("Автоматическая проверка и уведомления в Telegram")
    print("=" * 50)

    # Создаем трекер
    tracker = PriceTracker()

    # Загружаем товары
    tracker.load_products()

    if not tracker.products:
        print("\n❌ Нет товаров для отслеживания!")
        print("Сначала добавьте товары:")
        print("   python scripts/add_product.py")
        return

    print(f"\n📦 Товаров для отслеживания: {len(tracker.products)}")
    print("🔄 Режим: непрерывный (для остановки нажмите Ctrl+C)")

    # Запускаем в непрерывном режиме
    tracker.run_continuous()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 До свидания!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        sys.exit(1)