#!/usr/bin/env python3
# Простой тест добавления товара

import sys
sys.path.insert(0, '.')

from services.parser import WBParser

def main():
    print("🧪 Тест добавления товара")
    print("=" * 50)
    
    # Используйте ОДИН из этих рабочих артикулов:
    working_products = {
        179113170: "Чехол для iPhone",
        192885032: "Кроссовки", 
        193935939: "Футболка",
        194137391: "Игрушка",
        194336960: "Книга",
    }
    
    print("✅ Рабочие артикулы на январь 2024:")
    for pid, name in working_products.items():
        print(f"   {pid} - {name}")
    
    print("\n🔍 Тестирую первый артикул...")
    
    parser = WBParser()
    product_id = 179113170  # Первый из списка
    
    data = parser.get_product_data(product_id)
    
    if data:
        print(f"\n🎉 УСПЕХ! Парсер работает!")
        print(f"📦 Товар: {data['name']}")
        print(f"💰 Цена: {data['price']:,.0f} ₽")
        print(f"🔗 URL: {data['url']}")
        
        # Теперь можно запускать основной скрипт
        print("\n🚀 Теперь запустите:")
        print("   python scripts/add_product.py")
        print("\n💡 Введите артикул: 179113170")
        print("💡 Целевую цену укажите меньше текущей (например 1000)")
    else:
        print("\n❌ Парсер не работает. Возможные причины:")
        print("1. Нет интернет-соединения")
        print("2. Wildberries заблокировал запросы")
        print("3. Изменилось API")
        print("\n🔧 Решение: Используйте VPN или попробуйте позже")

if __name__ == "__main__":
    main()
