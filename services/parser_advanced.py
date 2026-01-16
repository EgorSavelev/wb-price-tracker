#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Улучшенный парсер Wildberries с Selenium как запасным вариантом
"""
import requests
import time
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class AdvancedWBParser:
    """Парсер с несколькими методами, включая Selenium"""

    def __init__(self, use_selenium_as_fallback=True):
        self.use_selenium = use_selenium_as_fallback
        self.session = requests.Session()
        self._setup_headers()

        # Инициализируем Selenium только если понадобится
        self.driver = None

    def _setup_headers(self):
        """Настройка заголовков для requests"""
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": "https://www.wildberries.ru/",
        })

    def get_product_data(self, product_id: int) -> Optional[Dict]:
        """
        Получает данные о товаре, пробуя разные методы
        """
        # Метод 1: Основное API (самый быстрый)
        data = self._method_api_v1(product_id)
        if data and data.get('price', 0) > 0:
            logger.info(f"Метод 1 успешен для {product_id}")
            return data

        # Метод 2: Альтернативное API
        data = self._method_api_v2(product_id)
        if data and data.get('price', 0) > 0:
            logger.info(f"Метод 2 успешен для {product_id}")
            return data

        # Метод 3: Selenium (если включен)
        if self.use_selenium:
            data = self._method_selenium(product_id)
            if data and data.get('price', 0) > 0:
                logger.info(f"Метод Selenium успешен для {product_id}")
                return data

        logger.warning(f"Все методы не сработали для {product_id}")
        return None

    def _method_api_v1(self, product_id: int) -> Optional[Dict]:
        """Основной API метод (текущий рабочий)"""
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
            if response.status_code != 200:
                return None

            data = response.json()
            products = data.get('data', {}).get('products', [])

            if not products:
                return None

            product = products[0]
            price = product.get('salePriceU') or product.get('priceU')

            if not price:
                return None

            return {
                "id": product_id,
                "name": product.get('name', f'Товар {product_id}'),
                "price": price / 100,
                "brand": product.get('brand', ''),
                "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                "available": True,
                "method": "api_v1"
            }

        except Exception as e:
            logger.debug(f"Метод API v1 не сработал: {e}")
            return None

    def _method_api_v2(self, product_id: int) -> Optional[Dict]:
        """Альтернативный API метод"""
        try:
            url = "https://card.wb.ru/cards/detail"
            params = {"nm": product_id}

            response = self.session.get(url, params=params, timeout=10)
            if response.status_code != 200:
                return None

            data = response.json()
            products = data.get('data', {}).get('products', [])

            if not products:
                return None

            product = products[0]
            price = product.get('salePriceU')

            if not price:
                return None

            return {
                "id": product_id,
                "name": product.get('name', f'Товар {product_id}'),
                "price": price / 100,
                "brand": product.get('brand', ''),
                "url": f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx",
                "available": True,
                "method": "api_v2"
            }

        except Exception:
            return None

    def _method_selenium(self, product_id: int) -> Optional[Dict]:
        """Метод через Selenium (запасной, медленный но надежный)"""
        try:
            # Ленивая инициализация драйвера
            if self.driver is None:
                self._init_selenium()

            url = f"https://www.wildberries.ru/catalog/{product_id}/detail.aspx"

            # Открываем страницу
            self.driver.get(url)
            time.sleep(3)  # Ждем загрузки

            # Проверяем, есть ли товар
            if "Товар не найден" in self.driver.page_source:
                return None

            # Пытаемся получить данные разными способами
            data = self._parse_selenium_page()
            if data:
                data.update({
                    "id": product_id,
                    "url": url,
                    "available": True,
                    "method": "selenium"
                })
                return data

            return None

        except Exception as e:
            logger.error(f"Ошибка Selenium для {product_id}: {e}")
            return None

    def _init_selenium(self):
        """Инициализация Selenium драйвера"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager

            # Настройки Chrome
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Без GUI
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

            # Автоматическая установка драйвера
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(5)

            logger.info("Selenium драйвер инициализирован")

        except ImportError:
            logger.error("Selenium не установлен. Установите: pip install selenium webdriver-manager")
            self.driver = None
        except Exception as e:
            logger.error(f"Ошибка инициализации Selenium: {e}")
            self.driver = None

    def _parse_selenium_page(self) -> Optional[Dict]:
        """Парсинг данных со страницы через Selenium"""
        try:
            from selenium.webdriver.common.by import By

            # 1. Пробуем получить название
            name = "Неизвестно"
            try:
                # Разные возможные селекторы для названия
                selectors = [
                    'h1.product-page__title',
                    'h1[data-link*="text{:product^goodsName}"',
                    'h1',
                    '.product-page__header-wrap h1'
                ]

                for selector in selectors:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if element.text.strip():
                            name = element.text.strip()
                            break
                    except:
                        continue
            except:
                pass

            # 2. Пробуем получить цену
            price = 0
            try:
                # Разные возможные селекторы для цены
                price_selectors = [
                    'ins.price-block__final-price',
                    'span.price-block__final-price',
                    '.final-price',
                    '[data-link*="formatPrice"]'
                ]

                for selector in price_selectors:
                    try:
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        price_text = element.text.strip()

                        # Очищаем текст цены
                        import re
                        cleaned = re.sub(r'[^\d.,]', '', price_text.replace(' ', ''))
                        cleaned = cleaned.replace(',', '.')

                        if cleaned:
                            price = float(cleaned)
                            break
                    except:
                        continue
            except:
                pass

            if price <= 0:
                return None

            return {
                "name": name[:200],  # Ограничиваем длину
                "price": price
            }

        except Exception as e:
            logger.error(f"Ошибка парсинга Selenium: {e}")
            return None

    def close(self):
        """Закрытие ресурсов"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def __del__(self):
        """Деструктор - закрываем драйвер при удалении"""
        self.close()


# Функция для тестирования
def test_parser():
    """Тест парсера"""
    parser = AdvancedWBParser(use_selenium_as_fallback=True)

    test_products = [
        179113170,  # Чехол для iPhone
        192885032,  # Кроссовки
        123456789,  # Несуществующий
    ]

    print("🧪 Тестирование улучшенного парсера")
    print("=" * 50)

    for pid in test_products:
        print(f"\n🔍 Товар {pid}:")

        start_time = time.time()
        data = parser.get_product_data(pid)
        elapsed = time.time() - start_time

        if data:
            print(f"✅ УСПЕХ ({data.get('method', 'unknown')}, {elapsed:.1f}с)")
            print(f"   📦 {data['name'][:50]}...")
            print(f"   💰 {data['price']:,.0f} ₽")
        else:
            print(f"❌ Не найден ({elapsed:.1f}с)")

    parser.close()
    print("\n" + "=" * 50)


if __name__ == "__main__":
    import sys

    # Настройка логирования
    logging.basicConfig(level=logging.INFO)

    # Если переданы аргументы - тестируем их
    if len(sys.argv) > 1:
        parser = AdvancedWBParser()
        for arg in sys.argv[1:]:
            if arg.isdigit():
                pid = int(arg)
                data = parser.get_product_data(pid)
                if data:
                    print(f"{pid}: {data['name'][:50]}... - {data['price']} ₽ ({data.get('method')})")
                else:
                    print(f"{pid}: не найден")
        parser.close()
    else:
        test_parser()