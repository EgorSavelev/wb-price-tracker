#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from services.parser import WBParser


def test_parser():
    print("🧪 Тестирование парсера Wildberries...")

    # Примеры реальных артикулов Wildberries
    test_products = [
        516314399,  # Замените на реальный артикул
        555412124,
    ]

    parser = WBParser()

    for product_id in test_products:
        print(f"\n🔍 Проверяем товар {product_id}...")
        data = parser.get_product_data(product_id)

        if data:
            print(f"✅ Успешно!")
            print(f"   Название: {data['name'][:50]}...")
            print(f"   Цена: {data['price']:,.0f} ₽")
            print(f"   URL: {data['url']}")
        else:
            print(f"❌ Не удалось получить данные")

    print("\n" + "=" * 50)
    print("Совет: Найдите любой товар на Wildberries и скопируйте артикул из URL")
    print("Пример URL: https://www.wildberries.ru/catalog/12345678/detail.aspx")
    print("Артикул: 12345678")


if __name__ == "__main__":
    test_parser()