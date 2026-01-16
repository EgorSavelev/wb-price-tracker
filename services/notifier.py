# notifier.py
"""������ services.notifier"""
import logging
from typing import Optional
from core.models import Product
from config.settings import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)


class Notifier:
    """Отправка уведомлений"""

    def __init__(self):
        self.bot = None
        if TELEGRAM_BOT_TOKEN:
            try:
                import telebot
                self.bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
                logger.info("Telegram бот инициализирован")
            except Exception as e:
                logger.error(f"Ошибка инициализации Telegram бота: {e}")
        else:
            logger.warning("TELEGRAM_BOT_TOKEN не установлен. Уведомления отключены.")

    def send_alert(self, product: Product, old_price: float, new_price: float):
        """Отправляет уведомление о падении цены"""
        if not self.bot or not TELEGRAM_CHAT_ID:
            logger.info(f"Цена изменилась, но уведомление не отправлено (не настроен Telegram)")
            return

        # Рассчитываем процент изменения
        if old_price > 0:
            change_percent = round((1 - new_price / old_price) * 100, 1)
            if change_percent < 0:
                change_text = f"↑ Рост на {abs(change_percent)}%"
            else:
                change_text = f"↓ Снижение на {change_percent}%"
        else:
            change_text = "Новая цена"

        # Форматируем сообщение
        message = (
            f"📊 *Изменение цены*\n\n"
            f"📦 *{product.name[:80]}...*\n"
            f"🔗 [Ссылка]({product.url})\n\n"
            f"💰 *Старая цена:* {old_price:,.0f} ₽\n"
            f"✅ *Новая цена:* {new_price:,.0f} ₽\n"
            f"📉 *{change_text}*\n\n"
            f"🎯 *Цель:* {product.target_price:,.0f} ₽\n"
            f"🕐 *Проверено:* {product.last_check.strftime('%d.%m.%Y %H:%M')}"
        )

        try:
            self.bot.send_message(
                TELEGRAM_CHAT_ID,
                message,
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            logger.info(f"Уведомление отправлено для товара {product.id}")
        except Exception as e:
            logger.error(f"Ошибка отправки Telegram: {e}")

    def send_test_message(self):
        """Тестовое сообщение для проверки настроек"""
        if not self.bot or not TELEGRAM_CHAT_ID:
            print("❌ Telegram не настроен")
            return False

        try:
            self.bot.send_message(
                TELEGRAM_CHAT_ID,
                "✅ Price Tracker запущен и готов к работе!",
                parse_mode='Markdown'
            )
            print("✅ Тестовое сообщение отправлено")
            return True
        except Exception as e:
            print(f"❌ Ошибка отправки тестового сообщения: {e}")
            return False