from uuid import uuid4

from orderflow.models import Order, OrderItem, OrderStatus
from orderflow.services.delivery import calculate_delivery
from orderflow.services.pricing import calculate_subtotal
from orderflow.storage.repository import OrderRepository


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self.repository = repository

    def create_order(
        self,
        customer: str,
        city: str,
        items: list[OrderItem],
        promo_code: str | None = None,
        paid: bool = False,
        notes: list[str] | None = None,
    ) -> Order:
        if not customer.strip():
            raise ValueError("Имя клиента обязательно")
        if not city.strip():
            raise ValueError("Город обязателен")
        if not items:
            raise ValueError("Добавьте хотя бы один товар")
        subtotal = calculate_subtotal(items, promo_code)
        delivery = calculate_delivery(city, subtotal)
        order = Order(
            id=uuid4().hex[:10],
            customer=customer.strip(),
            city=city.strip(),
            items=items,
            subtotal=round(subtotal, 2),
            delivery=round(delivery, 2),
            total=round(subtotal + delivery, 2),
            promo_code=promo_code or None,
            status=OrderStatus.PAID if paid else OrderStatus.NEW,
            notes=list(notes or []),
        )
        self.repository.save(order)
        return order

    def find_order(self, order_id: str) -> Order | None:
        return self.repository.get(order_id)

    def list_orders(self) -> list[Order]:
        return self.repository.list_all()

    def search_orders(self, query: str) -> list[Order]:
        return [
            order
            for order in self.repository.list_all()
            if query.lower() in order.customer.lower() or query in order.id
        ]

    def change_status(self, order_id: str, status: OrderStatus) -> Order:
        order = self._require(order_id)
        order.status = status
        self.repository.save(order)
        return order

    def cancel_order(self, order_id: str) -> Order:
        if self._require(order_id).status is OrderStatus.PAID:
            raise ValueError("Оплаченный заказ нельзя отменить")
        return self.change_status(order_id, OrderStatus.CANCELLED)

    def report(self) -> dict[str, float | int]:
        orders = self.repository.list_all()
        statuses = [order.status for order in orders]
        revenue = sum(o.total for o in orders if o.status is not OrderStatus.CANCELLED)
        return {
            "count": len(orders),
            "revenue": round(revenue, 2),
            "cancelled": statuses.count(OrderStatus.CANCELLED),
            "paid": statuses.count(OrderStatus.PAID),
        }

    def _require(self, order_id: str) -> Order:
        order = self.repository.get(order_id)
        if order is None:
            raise LookupError("Заказ не найден")
        return order
