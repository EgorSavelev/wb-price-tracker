# check_history.py
"""������ scripts.check_history"""
# !/usr/bin/env python3
"""
Просмотр истории цен для товара
"""

import sys
from pathlib import Path
import matplotlib.pyplot as plt
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.storage import Storage


def show_history():
    print("=" * 50)
    print("ПРОСМОТР ИСТОРИИ ЦЕН")
    print("=" * 50)

    product_id = input("Введите артикул товара: ").strip()

    if not product_id.isdigit():
        print("❌ Артикул должен содержать только цифры")
        return

    storage = Storage()

    # Получаем историю за 30 дней
    history = storage.get_price_history(int(product_id), days=30)

    if not history:
        print(f"❌ Нет данных для товара {product_id}")
        return

    print(f"\n📊 История цен за последние 30 дней:")
    print("-" * 50)

    for record in history[-10:]:  # Показываем последние 10 записей
        date_str = record.timestamp.strftime("%d.%m.%Y %H:%M")
        price_str = f"{record.price:,.0f} ₽"
        discount_str = f" ({record.discount}%)" if record.discount else ""
        print(f"{date_str}: {price_str}{discount_str}")

    # Предлагаем построить график
    plot = input("\n📈 Построить график? (y/n): ").lower()

    if plot == 'y':
        dates = [record.timestamp for record in history]
        prices = [record.price for record in history]

        plt.figure(figsize=(12, 6))
        plt.plot(dates, prices, marker='o', linewidth=2, markersize=4)
        plt.title(f'История цен для товара {product_id}')
        plt.xlabel('Дата')
        plt.ylabel('Цена (₽)')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'data/chart_{product_id}.png', dpi=100)
        print(f"✅ График сохранен: data/chart_{product_id}.png")

        if input("Показать график? (y/n): ").lower() == 'y':
            plt.show()


if __name__ == "__main__":
    show_history()