#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram бот для управления трекером
"""
import os
import sys
import telebot
from dotenv import load_dotenv
from pathlib import Path

# Добавляем путь к проекту
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Загружаем настройки
load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN or TOKEN == "your_bot_token_here":
    print("❌ Ошибка: TELEGRAM_BOT_TOKEN не настроен в .env файле")
    print("Откройте .env и замените 'your_bot_token_here' на реальный токен")
    sys.exit(1)

# Создаем бота
bot = telebot.TeleBot(TOKEN)


# Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user = message.from_user
    welcome_text = f"""
👋 Привет, {user.first_name}!

🤖 Я бот для отслеживания цен на Wildberries.

📊 Команды:
/start - показать это сообщение
/add <артикул> <целевая_цена> - добавить товар
/list - показать отслеживаемые товары
/check - проверить цены сейчас
/help - помощь

💰 Пример:
/add 12345678 9999
Добавит товар с артикулом 12345678 и будет уведомлять при цене ≤ 9999 ₽

Создано с ❤️ для отслеживания выгодных покупок!
    """
    bot.reply_to(message, welcome_text)
    print(f"✅ Пользователь {user.id} ({user.username}) запустил бота")


# Обработчик команды /help
@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
📚 Помощь по командам:

1. /start - Начало работы
2. /add <артикул> <цена> - Добавить товар
   Пример: /add 179113170 1500
3. /list - Показать все товары
4. /check - Проверить цены сейчас
5. /delete <артикул> - Удалить товар
6. /status - Статус трекера

🔍 Как получить артикул:
1. Откройте товар на Wildberries
2. Скопируйте цифры из URL:
   https://www.wildberries.ru/catalog/12345678/detail.aspx
   Артикул: 12345678
    """
    bot.reply_to(message, help_text)


# Обработчик команды /add
@bot.message_handler(commands=['add'])
def add_product(message):
    try:
        # Разбираем команду: /add 12345678 9999
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "❌ Формат: /add <артикул> <целевая_цена>\nПример: /add 179113170 1500")
            return

        product_id = int(args[1])
        target_price = float(args[2])

        bot.reply_to(message, f"🔄 Добавляю товар {product_id}...")

        # Импортируем здесь, чтобы не мешать работе бота
        try:
            from services.parser import WBParser
            from services.storage import Storage
            from core.models import Product

            # Получаем данные о товаре
            parser = WBParser()
            product_data = parser.get_product_data(product_id)

            if not product_data:
                bot.reply_to(message, f"❌ Не удалось найти товар {product_id}")
                return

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

            response = f"""
✅ Товар добавлен!

📦 {product_data['name'][:50]}...
🔢 Артикул: {product_id}
💰 Текущая цена: {product_data['price']:,.0f} ₽
🎯 Цель: {target_price:,.0f} ₽
📉 Нужно снижение: {((product_data['price'] - target_price) / product_data['price'] * 100):.1f}%

Я буду уведомлять при достижении цели!
            """
            bot.reply_to(message, response)

        except ImportError as e:
            bot.reply_to(message, f"❌ Ошибка импорта: {e}")

    except ValueError:
        bot.reply_to(message, "❌ Неверный формат. Артикул и цена должны быть числами")
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


# Обработчик команды /list
@bot.message_handler(commands=['list'])
def list_products(message):
    try:
        from services.storage import Storage

        storage = Storage()
        products = storage.get_all_products()

        if not products:
            bot.reply_to(message, "📦 Нет отслеживаемых товаров")
            return

        response = f"📦 Отслеживается {len(products)} товаров:\n\n"

        for i, product in enumerate(products, 1):
            status = "✅" if product.is_active else "❌"
            price_info = f"{product.current_price:,.0f} ₽" if product.current_price else "?"
            response += f"{i}. {status} {product.name[:40]}...\n"
            response += f"   🔢 {product.id} | 💰 {price_info} | 🎯 {product.target_price:,.0f} ₽\n\n"

        bot.reply_to(message, response)

    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


# Обработчик команды /check
@bot.message_handler(commands=['check'])
def check_prices(message):
    try:
        from core.tracker import PriceTracker

        bot.reply_to(message, "🔄 Проверяю цены...")

        tracker = PriceTracker()
        tracker.load_products()

        if not tracker.products:
            bot.reply_to(message, "❌ Нет товаров для проверки")
            return

        changes = tracker.check_all_products()

        if changes > 0:
            bot.reply_to(message, f"✅ Проверка завершена. Обнаружено изменений: {changes}")
        else:
            bot.reply_to(message, "✅ Проверка завершена. Изменений нет")

    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")


# Обработчик любых других сообщений
@bot.message_handler(func=lambda message: True)
def echo_all(message):
    bot.reply_to(message, "🤖 Я не понимаю эту команду. Напишите /help для списка команд")


# Запуск бота
def main():
    print("🚀 Запуск Telegram бота...")

    try:
        # Получаем информацию о боте
        bot_info = bot.get_me()
        print(f"✅ Бот: @{bot_info.username} ({bot_info.first_name})")
        print(f"✅ ID бота: {bot_info.id}")
        print("📱 Бот запущен. Напишите /start в Telegram")

        # Запускаем опрос
        bot.infinity_polling(timeout=10, long_polling_timeout=5)

    except telebot.apihelper.ApiException as e:
        print(f"❌ Ошибка Telegram API: {e}")
        print("Проверьте:")
        print("1. Правильность токена в .env файле")
        print("2. Интернет-соединение")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    main()