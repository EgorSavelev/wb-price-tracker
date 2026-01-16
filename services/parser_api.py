#!/usr/bin/env python3
"""
Альтернативный парсер через официальное API Wildberries
"""
import requests
import json
import logging
from typing import Dict, Optional
from config.settings import USER_AGENT, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


class WBApiParser:
    """Парсер через внутреннее API Wildberries"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        })

    def get_product_data(self, product_id: int) -> Optional[Dict]:
        """
        Получает данные через официальное API
        """
        try:
            # API для получения деталей товара
            api_url = f"https://card.wb.ru/cards/detail"
            params = {
                "nm": product_id,  # Артикул
                "curr": "rub",  # Валюта
                "lang": "ru",  # Язык
                "dest": -1257786,  # Гео (Москва)
            }

            response = self.session.get(
                api_url,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            if response.status_code != 200:
                logger.error(f"API вернуло {response.status_code}")
                return None

            data = response.json()

            # Разбираем ответ API
            products = data.get("data", {}).get("products", [])
            if not products:
                return None

            product = products[0]

            # Извлекаем данные
            name = product.get("name", "Неизвестно")
            price = product.get("salePriceU")

            if price:
                price = price / 100  # Конвертируем из копеек

            # URL товара
            url = f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx"

            # Дополнительная информация
            rating = product.get("rating", 0)
            feedbacks = product.get("feedbacks", 0)
            brand = product.get("brand", "")

            return {
                "id": product_id,
                "name": name,
                "price": price,
                "brand": brand,
                "rating": rating,
                "feedbacks": feedbacks,
                "url": url,
                "available": True
            }

        except Exception as e:
            logger.error(f"Ошибка API парсера: {e}")
            return None


# Обновленный основной парсер
class WBParser(WBApiParser):
    """Основной парсер (наследуется от API парсера)"""
    pass