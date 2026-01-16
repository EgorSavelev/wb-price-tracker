#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Основной парсер Wildberries
Использует улучшенный парсер с Selenium как запасным вариантом
"""
import sys
import os

# Добавляем путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # Пробуем импортировать улучшенный парсер
    from services.parser_advanced import AdvancedWBParser as WBParser

    print("✅ Используется улучшенный парсер с Selenium")
except ImportError:
    # Запасной вариант - простой парсер
    print("⚠️  Улучшенный парсер не найден, использую простой")

    import requests
    import logging

    logger = logging.getLogger(__name__)


    class WBParser:
        """Простой парсер (запасной вариант)"""

        def __init__(self):
            self.session = requests.Session()
            self.session.headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })

        def get_product_data(self, product_id):
            """Простой метод"""
            try:
                url = "https://card.wb.ru/cards/v1/detail"
                params = {
                    "appType": 1,
                    "curr": "rub",
                    "dest": -1257786,
                    "spp": 30,
                    "nm": product_id
                }

                response = self.session.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    products = data.get('data', {}).get('products', [])

                    if products:
                        product = products[0]
                        price = product.get('salePriceU') or product.get('priceU')

                        if price:
                            return {
                                "id": product_id,
                                "name": product.get('name', f'Товар {product_id}'),
                                "price": price / 100,
                                "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                                "available": True
                            }
            except Exception as e:
                logger.error(f"Ошибка: {e}")

            return None

# Для обратной совместимости
if __name__ == "__main__":
    # Тест парсера
    parser = WBParser()

    # Тестовые артикулы
    test_ids = sys.argv[1:] if len(sys.argv) > 1 else [179113170, 192885032]

    for pid_str in test_ids:
        if pid_str.isdigit():
            pid = int(pid_str)
            print(f"\n🔍 Товар {pid}:")
            data = parser.get_product_data(pid)
            if data:
                print(f"✅ {data['name'][:50]}...")
                print(f"   💰 {data['price']:,.0f} ₽")
            else:
                print("❌ Не найден")