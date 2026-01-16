#!/usr/bin/env python3
"""
Скрипт для добавления товара в отслеживание
"""

import sys
import os

# Добавляем корневую директорию проекта в путь Python
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)  # Поднимаемся на уровень выше scripts/
sys.path.insert(0, project_root)

print(f"📁 Рабочая директория: {os.getcwd()}")
print(f"📁 Корень проекта: {project_root}")
print(f"📁 Python path: {sys.path}")

try:
    # Теперь импортируем
    from services.parser import WBParser
    from services.storage import Storage
    from core.models import Product

    print("✅ Все модули успешно импортированы!")

except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("\n🔍 Проверяем наличие файлов...")

    # Проверяем структуру
    check_files = [
        "services/parser.py",
        "services/__init__.py",
        "core/models.py",
        "core/__init__.py"
    ]

    for file in check_files:
        full_path = os.path.join(project_root, file)
        if os.path.exists(full_path):
            print(f"✅ {file} существует")
        else:
            print(f"❌ {file} отсутствует!")

    sys.exit(1)


def main():
    print("=" * 50)
    print("ДОБАВЛЕНИЕ ТОВАРА WILDBERRIES")
    print("=" * 50)

    # Получаем артикул
    user_input = input("\nВведите артикул товара: ").strip()

    if not user_input.isdigit():
        print("❌ Артикул должен содержать только цифры")
        return

    product_id = int(user_input)

    print(f"\n🔍 Ищу товар {product_id}...")

    # Парсим информацию
    parser = WBParser()
    product_data = parser.get_product_data(product_id)

    if not product_data:
        print("❌ Не удалось получить информацию о товаре")
        print("Попробуйте другой артикул или проверьте подключение к интернету")
        return

    print(f"\n✅ Товар найден:")
    print(f"   Название: {product_data['name'][:80]}...")
    print(f"   Цена: {product_data['price']:,.0f} ₽")

    # Запрашиваем целевую цену
    while True:
        try:
            target_input = input("\n🎯 Введите целевую цену (₽): ").strip()
            target_price = float(target_input)

            if target_price <= 0:
                print("Цена должна быть больше 0")
                continue

            break
        except ValueError:
            print("❌ Введите число (например: 9999)")

    # Создаем и сохраняем товар
    product = Product(
        id=product_id,
        name=product_data['name'],
        url=product_data['url'],
        target_price=target_price,
        current_price=product_data['price'],
        is_active=True
    )

    storage = Storage()
    storage.save_product(product)

    print("\n" + "=" * 50)
    print("✅ ТОВАР ДОБАВЛЕН!")
    print(f"   Артикул: {product_id}")
    print(f"   Цель: {target_price:,.0f} ₽")
    print(f"   Текущая цена: {product_data['price']:,.0f} ₽")
    print("=" * 50)


if __name__ == "__main__":
    main()