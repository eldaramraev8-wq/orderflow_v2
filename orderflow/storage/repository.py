import json
from pathlib import Path
from typing import Protocol

from orderflow.models import Order, OrderItem, OrderStatus


class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...

    def get(self, order_id: str) -> Order | None: ...

    def list_all(self) -> list[Order]: ...


class JsonOrderRepository:
    def __init__(self, path: str | Path = "data/orders.json") -> None:
        self.path = Path(path)

    def _read(self) -> list[dict[str, object]]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("Файл заказов должен содержать список")
        return data

    def _write(self, data: list[dict[str, object]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    @staticmethod
    def _to_dict(order: Order) -> dict[str, object]:
        return {
            "id": order.id,
            "customer": order.customer,
            "city": order.city,
            "items": [
                {"name": item.name, "price": item.price, "quantity": item.quantity}
                for item in order.items
            ],
            "subtotal": order.subtotal,
            "delivery": order.delivery,
            "total": order.total,
            "status": order.status.value,
            "promo_code": order.promo_code,
            "created_at": order.created_at,
            "notes": order.notes,
        }

    @staticmethod
    def _from_dict(data: dict[str, object]) -> Order:
        raw_items = data["items"]
        if not isinstance(raw_items, list):
            raise ValueError("Некорректный список товаров")
        items = [OrderItem(**item) for item in raw_items]
        return Order(
            id=str(data["id"]),
            customer=str(data["customer"]),
            city=str(data["city"]),
            items=items,
            subtotal=float(data["subtotal"]),
            delivery=float(data["delivery"]),
            total=float(data["total"]),
            status=OrderStatus(str(data["status"])),
            promo_code=data.get("promo_code"),
            created_at=str(data["created_at"]),
            notes=list(data.get("notes", [])),
        )

    def save(self, order: Order) -> None:
        records = self._read()
        payload = self._to_dict(order)
        for index, record in enumerate(records):
            if record.get("id") == order.id:
                records[index] = payload
                break
        else:
            records.append(payload)
        self._write(records)

    def get(self, order_id: str) -> Order | None:
        for record in self._read():
            if str(record.get("id")) == order_id:
                return self._from_dict(record)
        return None

    def list_all(self) -> list[Order]:
        return [self._from_dict(record) for record in self._read()]
