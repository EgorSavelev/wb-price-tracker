# tracker.py
"""������ core.tracker"""
import time
import logging
from datetime import datetime
from typing import List
from core.models import Product, PriceRecord
from services.parser import WBParser
from services.storage import Storage
from services.notifier import Notifier
from config.settings import (
    CHECK_INTERVAL_MINUTES,
    PRICE_DROP_THRESHOLD_PERCENT,
    DELAY_BETWEEN_REQUESTS
)

logger = logging.getLogger(__name__)


class PriceTracker:
    """Основной класс трекера"""

    def __init__(self):
        self.parser = WBParser()
        self.storage = Storage()
        self.notifier = Notifier()
        self.products: List[Product] = []

    def load_products(self):
        """Загружает список товаров для отслеживания"""
        self.products = self.storage.get_all_products()
        logger.info(f"Загружено {len(self.products)} товаров")

    def check_product(self, product: Product) -> bool:
        """
        Проверяет цену одного товара
        Возвращает True если цена изменилась
        """
        try:
            # Получаем актуальные данные
            data = self.parser.get_product_data(product.id)

            if not data:
                logger.warning(f"Не удалось получить данные для товара {product.id}")
                return False

            new_price = data['price']
            old_price = product.current_price

            # Обновляем информацию о товаре
            product.name = data['name']
            product.current_price = new_price
            product.last_check = datetime.now()

            # Сохраняем обновленный товар
            self.storage.save_product(product)

            # Сохраняем в историю
            record = PriceRecord(
                product_id=product.id,
                price=new_price,
                timestamp=datetime.now()
            )
            self.storage.save_price_record(record)

            # Проверяем значительное изменение цены
            if old_price and old_price > 0:
                price_drop_percent = ((old_price - new_price) / old_price) * 100

                # Если цена упала больше чем на порог
                if price_drop_percent >= PRICE_DROP_THRESHOLD_PERCENT:
                    logger.info(f"Цена упала на {price_drop_percent:.1f}% для {product.id}")
                    self.notifier.send_alert(product, old_price, new_price)
                    return True

                # Если цена достигла цели
                if product.target_price and new_price <= product.target_price:
                    logger.info(f"Достигнута целевая цена для {product.id}")
                    self.notifier.send_alert(product, old_price, new_price)
                    return True

            return False

        except Exception as e:
            logger.error(f"Ошибка при проверке товара {product.id}: {e}")
            return False

    def check_all_products(self):
        """Проверяет все активные товары"""
        logger.info("Начинаем проверку всех товаров...")

        changes_detected = 0
        active_products = [p for p in self.products if p.is_active]

        for i, product in enumerate(active_products, 1):
            logger.info(f"Проверяем товар {i}/{len(active_products)}: {product.id}")

            changed = self.check_product(product)
            if changed:
                changes_detected += 1

            # Пауза между запросами (чтобы не заблокировали)
            if i < len(active_products):
                time.sleep(DELAY_BETWEEN_REQUESTS)

        logger.info(f"Проверка завершена. Изменений: {changes_detected}")
        return changes_detected

    def run_once(self):
        """Однократная проверка всех товаров"""
        self.load_products()
        return self.check_all_products()

    def run_continuous(self):
        """Непрерывная работа с интервалами"""
        logger.info("Запуск трекера в непрерывном режиме...")

        # Отправляем тестовое сообщение при старте
        self.notifier.send_test_message()

        while True:
            try:
                print(f"\n{'=' * 50}")
                print(f"Запуск проверки: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")

                changes = self.run_once()

                if changes > 0:
                    print(f"Обнаружено изменений: {changes}")
                else:
                    print("Изменений не обнаружено")

                print(f"Следующая проверка через {CHECK_INTERVAL_MINUTES} минут...")
                print(f"{'=' * 50}\n")

                # Ждем до следующей проверки
                time.sleep(CHECK_INTERVAL_MINUTES * 60)

            except KeyboardInterrupt:
                print("\n\n🛑 Трекер остановлен пользователем")
                break
            except Exception as e:
                logger.error(f"Критическая ошибка: {e}")
                print(f"Ошибка: {e}. Повтор через 5 минут...")
                time.sleep(300)  # 5 минут