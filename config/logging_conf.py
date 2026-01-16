# logging_conf.py
"""������ config.logging_conf"""
import logging
from pathlib import Path
from config.settings import LOG_DIR


def setup_logging():
    """Настройка логирования"""
    # Создаем логгер
    logger = logging.getLogger()
    logger.setLevel(logging.INFO