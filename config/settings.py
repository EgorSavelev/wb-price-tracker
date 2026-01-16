# settings.py
"""������ config.settings"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

# Базовый путь
BASE_DIR = Path(__file__).resolve().parent.parent

# Пути к файлам данных
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)  # Создаем, если нет
PRODUCTS_FILE = DATA_DIR / "products.json"
DB_FILE = DATA_DIR / "price_history.db"
LOG_DIR = DATA_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Настройки Wildberries
WB_BASE_URL = "https://www.wildberries.ru"

# Заголовки для парсера (маскируемся под браузер)
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# Таймаут запросов (секунды)
REQUEST_TIMEOUT = 10

# Настройки из .env файла
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
DELAY_BETWEEN_REQUESTS = int(os.getenv("DELAY_BETWEEN_REQUESTS", "2"))
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))
PRICE_DROP_THRESHOLD_PERCENT = int(os.getenv("PRICE_DROP_THRESHOLD_PERCENT", "5"))