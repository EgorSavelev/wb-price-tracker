#!/usr/bin/env python3
"""
Тест импорта модулей
"""
import sys
import os

print("Текущая директория:", os.getcwd())
print("Python path:", sys.path)

# Попробуем импортировать по-разному
try:
    # Способ 1: Прямой импорт
    from services.parser import WBParser

    print("✅ Успешно через прямой импорт")
except ImportError as e:
    print(f"❌ Ошибка прямого импорта: {e}")

    try:
        # Способ 2: Добавляем путь вручную
        import sys

        sys.path.insert(0, os.getcwd())
        from services.parser import WBParser

        print("✅ Успешно после добавления пути")
    except ImportError as e2:
        print(f"❌ Все еще ошибка: {e2}")

        try:
            # Способ 3: Проверяем структуру
            print("\n🔍 Проверяем структуру проекта:")
            import os

            folders = ['config', 'core', 'services', 'utils', 'scripts']
            for folder in folders:
                if os.path.exists(folder):
                    init_file = os.path.join(folder, '__init__.py')
                    if os.path.exists(init_file):
                        print(f"✅ {folder}/__init__.py существует")
                    else:
                        print(f"❌ {folder}/__init__.py отсутствует!")
                else:
                    print(f"❌ Папка {folder} не существует!")

            # Проверяем parser.py
            parser_file = os.path.join('services', 'parser.py')
            if os.path.exists(parser_file):
                print(f"✅ services/parser.py существует")
                # Показываем первые строки файла
                with open(parser_file, 'r') as f:
                    content = f.read(500)
                    print(f"\nПервые 500 символов parser.py:")
                    print("-" * 50)
                    print(content)
                    print("-" * 50)
            else:
                print(f"❌ services/parser.py не существует!")
        except Exception as e3:
            print(f"❌ Ошибка при проверке: {e3}")