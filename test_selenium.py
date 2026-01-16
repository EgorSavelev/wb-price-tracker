#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тест Selenium парсера
"""
import sys
import os

# Добавляем путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_selenium_directly():
    """Прямой тест Selenium без оберток"""
    print("🧪 Прямой тест Selenium")
    print("=" * 50)

    try:
        # Пробуем импортировать Selenium
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.by import By
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service

        print("✅ Selenium установлен")

        # Настройки браузера
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Без окна
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        # Автоустановка драйвера
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)

        # Тестовый артикул
        test_id = 179113170
        url = f"https://www.wildberries.ru/catalog/{test_id}/detail.aspx"

        print(f"🌐 Открываю: {url}")
        driver.get(url)

        # Ждем загрузки
        import time
        time.sleep(3)

        # Проверяем заголовок
        print(f"📄 Заголовок страницы: {driver.title[:50]}...")

        # Пробуем найти название
        try:
            name_element = driver.find_element(By.TAG_NAME, 'h1')
            print(f"✅ Название найдено: {name_element.text[:50]}...")
        except:
            print("❌ Не удалось найти название")

        # Пробуем найти цену
        try:
            # Разные возможные селекторы
            price_selectors = [
                'ins.price-block__final-price',
                'span.price-block__final-price',
                '.final-price',
                '[data-link*="formatPrice"]'
            ]

            price = None
            for selector in price_selectors:
                try:
                    element = driver.find_element(By.CSS_SELECTOR, selector)
                    price_text = element.text.strip()
                    print(f"✅ Цена найдена ({selector}): {price_text}")
                    price = price_text
                    break
                except:
                    continue

            if not price:
                print("❌ Не удалось найти цену")

        except Exception as e:
            print(f"❌ Ошибка поиска цены: {e}")

        # Делаем скриншот для проверки
        screenshot_path = "selenium_test.png"
        driver.save_screenshot(screenshot_path)
        print(f"📸 Скриншот сохранен: {screenshot_path}")

        # Закрываем браузер
        driver.quit()
        print("✅ Браузер закрыт")

    except ImportError as e:
        print(f"❌ Selenium не установлен: {e}")
        print("\n📦 Установите зависимости:")
        print("   pip install selenium webdriver-manager")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def test_improved_parser():
    """Тест улучшенного парсера"""
    print("\n" + "=" * 50)
    print("🧪 Тест улучшенного парсера")
    print("=" * 50)

    try:
        from services.parser_advanced import AdvancedWBParser

        parser = AdvancedWBParser(use_selenium_as_fallback=True)

        test_ids = [305230572, 305230572, 305230572]

        for pid in test_ids:
            print(f"\n🔍 Товар {pid}:")
            data = parser.get_product_data(pid)

            if data:
                print(f"✅ {data['name'][:50]}...")
                print(f"   💰 {data['price']:,.0f} ₽")
                print(f"   🛠️  Метод: {data.get('method', 'unknown')}")
            else:
                print("❌ Не найден")

        parser.close()

    except Exception as e:
        print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    print("🚀 Запуск тестов парсера")

    # Тест 1: Прямой Selenium
    test_selenium_directly()

    # Тест 2: Улучшенный парсер
    test_improved_parser()

    print("\n" + "=" * 50)
    print("✅ Тесты завершены")