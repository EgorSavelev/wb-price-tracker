# storage.py
"""������ services.storage"""
import json
import sqlite3
from datetime import datetime
from typing import List, Optional
from pathlib import Path
from core.models import Product, PriceRecord
from config.settings import PRODUCTS_FILE, DB_FILE


class Storage:
    """Хранение данных о товарах и истории цен"""

    def __init__(self):
        self._init_db()

    def _init_db(self):
        """Инициализация базы данных SQLite"""
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Таблица истории цен
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                discount INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Индексы для быстрого поиска
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_product_id 
            ON price_history(product_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON price_history(timestamp)
        """)

        conn.commit()
        conn.close()
        print(f"✅ База данных инициализирована: {DB_FILE}")

    def save_product(self, product: Product):
        """Сохраняет или обновляет товар"""
        products = self.get_all_products()

        # Проверяем, существует ли уже такой товар
        product_exists = False
        for i, p in enumerate(products):
            if p.id == product.id:
                products[i] = product
                product_exists = True
                break

        if not product_exists:
            products.append(product)

        # Сохраняем в JSON
        with open(PRODUCTS_FILE, 'w', encoding='utf-8') as f:
            # Конвертируем в словари
            products_data = []
            for p in products:
                product_dict = p.dict()
                # Конвертируем datetime в строку
                if p.last_check:
                    product_dict['last_check'] = p.last_check.isoformat()
                products_data.append(product_dict)

            json.dump(products_data, f, ensure_ascii=False, indent=2)

        print(f"✅ Товар {product.id} сохранен")

    def get_all_products(self) -> List[Product]:
        """Возвращает все отслеживаемые товары"""
        if not PRODUCTS_FILE.exists():
            return []

        try:
            with open(PRODUCTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)

            products = []
            for item in data:
                # Преобразуем строку обратно в datetime
                if item.get('last_check'):
                    item['last_check'] = datetime.fromisoformat(item['last_check'])
                products.append(Product(**item))

            return products
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def get_product(self, product_id: int) -> Optional[Product]:
        """Находит товар по ID"""
        products = self.get_all_products()
        for product in products:
            if product.id == product_id:
                return product
        return None

    def delete_product(self, product_id: int):
        """Удаляет товар из отслеживания"""
        products = self.get_all_products()
        products = [p for p in products if p.id != product_id]

        with open(PRODUCTS_FILE, 'w', encoding='utf-8') as f:
            products_data = [p.dict() for p in products]
            json.dump(products_data, f, ensure_ascii=False, indent=2)

        print(f"✅ Товар {product_id} удален")

    def save_price_record(self, record: PriceRecord):
        """Сохраняет запись о цене в базу"""
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO price_history (product_id, price, discount, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            record.product_id,
            record.price,
            record.discount,
            record.timestamp.isoformat()
        ))

        conn.commit()
        conn.close()

    def get_price_history(self, product_id: int, days: int = 7) -> List[PriceRecord]:
        """Возвращает историю цен за последние N дней"""
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # Для доступа по имени колонки
        cursor = conn.cursor()

        cursor.execute("""
            SELECT product_id, price, discount, timestamp
            FROM price_history
            WHERE product_id = ? AND timestamp >= datetime('now', ?)
            ORDER BY timestamp
        """, (product_id, f'-{days} days'))

        records = []
        for row in cursor.fetchall():
            record = PriceRecord(
                product_id=row['product_id'],
                price=row['price'],
                discount=row['discount'],
                timestamp=datetime.fromisoformat(row['timestamp'])
            )
            records.append(record)

        conn.close()
        return records