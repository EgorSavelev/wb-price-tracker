import os

structure = {
    "config": ["__init__.py", "settings.py", "logging_conf.py"],
    "core": ["__init__.py", "tracker.py", "models.py"],
    "services": ["__init__.py", "parser.py", "storage.py", "notifier.py"],
    "utils": ["__init__.py", "helpers.py", "exceptions.py"],
    "scripts": ["__init__.py", "add_product.py", "run_tracker.py", "check_history.py"],
    "data": ["products.json"],
}

# Создаем директории и файлы
for folder, files in structure.items():
    os.makedirs(folder, exist_ok=True)
    for file in files:
        filepath = os.path.join(folder, file)
        with open(filepath, 'w') as f:
            if file.endswith('.py'):
                f.write(f'# {file}\n"""Модуль {folder}.{file[:-3]}"""\n')
        print(f"Создан: {filepath}")

# Создаем корневые файлы
root_files = ["requirements.txt", ".env.example", "README.md", ".gitignore"]
for file in root_files:
    with open(file, 'w') as f:
        f.write("")
    print(f"Создан: {file}")

print("\n✅ Структура проекта создана!")