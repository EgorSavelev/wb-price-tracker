# models.py
"""������ core.models"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl


class Product(BaseModel):
    """Модель товара для отслеживания"""
    id: int = Field(description="Артикул Wildberries")
    name: str = Field(description="Название товара")
    url: HttpUrl = Field(description="Ссылка на товар")
    target_price: float = Field(description="Целевая цена для уведомления")
    current_price: Optional[float] = Field(None, description="Текущая цена")
    last_check: Optional[datetime] = Field(None, description="Время последней проверки")
    is_active: bool = Field(True, description="Активно ли отслеживание")

    def __str__(self):
        return f"{self.name[:50]}... (арт: {self.id})"


class PriceRecord(BaseModel):
    """Запись истории цен"""
    product_id: int
    price: float
    timestamp: datetime
    discount: Optional[int] = None