#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Исправленный парсер Wildberries
"""
import requests
import json
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class WBParser:
    """Парсер Wildberries с несколькими методами"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": "https://www.wildberries.ru/",
        })

    def get_product_data(self, product_id: int) -> Optional[Dict]:
        """
        Получает данные товара - пробуем несколько методов
        """
        # Пробуем все методы по очереди
        methods = [
            self._method_api_detail,  # Метод 1: API деталей
            self._method_card_api,  # Метод 2: Card API
            self._method_web_detail,  # Метод 3: Веб-страница
        ]

        for i, method in enumerate(methods, 1):
            try:
                print(f"🔄 Метод {i} для товара {product_id}...")
                data = method(product_id)
                if data and data.get('price') and data.get('price') > 0:
                    print(f"✅ Метод {i} успешен!")
                    return data
            except Exception as e:
                logger.debug(f"Метод {i} не сработал: {e}")
                continue

        print(f"❌ Все методы не сработали для товара {product_id}")
        return None

    def _method_api_detail(self, product_id: int) -> Optional[Dict]:
        """Метод 1: Через API деталей товара"""
        url = f"https://wbx-content-v2.wbstatic.net/ru/{product_id}.json"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()

                # Извлекаем данные из JSON
                product_name = data.get('imt_name', 'Неизвестно')

                # Ищем цену в разных местах
                price = None
                if 'sizes' in data and data['sizes']:
                    size = data['sizes'][0]
                    if 'price' in size:
                        price = size['price'] / 100  # Конвертируем из копеек

                if price:
                    return {
                        "id": product_id,
                        "name": product_name,
                        "price": price,
                        "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                        "available": True
                    }
        except:
            pass
        return None

    def _method_card_api(self, product_id: int) -> Optional[Dict]:
        """Метод 2: Через card.wb.ru API (основной)"""
        # Генерируем basket (по алгоритму WB)
        basket = str(product_id)[:3]
        if len(str(product_id)) == 8:
            basket = '01'
            if str(product_id)[0] == '1':
                basket = '01'
            elif str(product_id)[0] == '2':
                basket = '02'
            elif str(product_id)[0] == '3':
                basket = '03'

        url = f"https://basket-{basket}.wb.ru/vol{str(product_id)[:-5]}/part{str(product_id)[:-3]}/{product_id}/info/ru/card.json"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()

                # Извлекаем данные
                product_name = data.get('imt_name', data.get('selling', {}).get('brand_name', 'Неизвестно'))
                price = data.get('salePriceU')

                if price:
                    price = price / 100  # Конвертируем из копеек

                    return {
                        "id": product_id,
                        "name": product_name,
                        "price": price,
                        "brand": data.get('selling', {}).get('brand_name', ''),
                        "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                        "available": True
                    }
        except:
            pass

        # Пробуем альтернативный URL
        try:
            alt_url = f"https://card.wb.ru/cards/detail?nm={product_id}"
            response = self.session.get(alt_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                products = data.get('data', {}).get('products', [])

                if products:
                    product = products[0]
                    return {
                        "id": product_id,
                        "name": product.get('name', 'Неизвестно'),
                        "price": product.get('salePriceU', 0) / 100,
                        "brand": product.get('brand', ''),
                        "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                        "available": True
                    }
        except:
            pass

        return None

    def _method_web_detail(self, product_id: int) -> Optional[Dict]:
        """Метод 3: Парсинг веб-страницы"""
        url = f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                html = response.text

                # Ищем название в HTML
                import re

                # Ищем в JSON-LD
                json_ld_pattern = r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>'
                match = re.search(json_ld_pattern, html, re.DOTALL)

                if match:
                    try:
                        data = json.loads(match.group(1))
                        if isinstance(data, list):
                            data = data[0]

                        name = data.get('name', '')
                        price = data.get('offers', {}).get('price')

                        if price and name:
                            return {
                                "id": product_id,
                                "name": name,
                                "price": float(price),
                                "url": url,
                                "available": True
                            }
                    except:
                        pass

                # Ищем в скриптах с данными
                script_pattern = r'window\.dataLayer\s*=\s*(\[.*?\]);'
                match = re.search(script_pattern, html, re.DOTALL)

                if match:
                    try:
                        data = json.loads(match.group(1))
                        if data and isinstance(data, list):
                            for item in data:
                                if 'ecommerce' in item:
                                    detail = item['ecommerce'].get('detail', {})
                                    if detail:
                                        name = detail.get('products', [{}])[0].get('name', '')
                                        price = detail.get('products', [{}])[0].get('price', 0)

                                        if price > 0:
                                            return {
                                                "id": product_id,
                                                "name": name,
                                                "price": price,
                                                "url": url,
                                                "available": True
                                            }
                    except:
                        pass
        except:
            pass

        return None


# Тест парсера
def test_parser():
    """Тестирование парсера с разными товарами"""
    parser = WBParser()

    # Тестовые артикулы (реальные товары на WB)
    test_products = [
        482705841,  # Детская камера
        568356623,  # Кроссовки
        123456789,  # Несуществующий (для теста)
        305230572,  # Футболка
    ]

    for product_id in test_products:
        print(f"\n🔍 Тестируем товар {product_id}...")
        data = parser.get_product_data(product_id)

        if data:
            print(f"✅ УСПЕХ!")
            print(f"   Название: {data['name'][:60]}...")
            print(f"   Цена: {data['price']:,.0f} ₽")
            print(f"   URL: {data['url']}")
        else:
            print(f"❌ Товар {product_id} не найден или недоступен")


if __name__ == "__main__":
    test_parser()