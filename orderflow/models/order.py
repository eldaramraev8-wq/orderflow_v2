from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class OrderStatus(StrEnum):
    NEW = "new"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class OrderItem:
    name: str
    price: float
    quantity: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Название товара обязательно")
        if self.price < 0:
            raise ValueError("Цена не может быть отрицательной")
        if self.quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")

    @property
    def line_total(self) -> float:
        return self.price * self.quantity


@dataclass(slots=True)
class Order:
    id: str
    customer: str
    city: str
    items: list[OrderItem]
    subtotal: float
    delivery: float
    total: float
    status: OrderStatus = OrderStatus.NEW
    promo_code: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    notes: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.customer.strip():
            raise ValueError("Имя клиента обязательно")
        if not self.city.strip():
            raise ValueError("Город обязателен")
        if not self.items:
            raise ValueError("Заказ должен содержать хотя бы один товар")
