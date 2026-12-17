import pytest

from orderflow.models import OrderItem, OrderStatus


def test_create_order_calculates_total(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Клавиатура", 10000, 2)])
    assert order.subtotal == 20000
    assert order.delivery == 700
    assert order.total == 20700


def test_create_order_applies_promo(service: object) -> None:
    order = service.create_order("Илья", "Almaty", [OrderItem("Мышь", 10000, 1)], "WELCOME")
    assert order.subtotal == 9000
    assert order.total == 9700


def test_unknown_promo_does_not_change_price(service: object) -> None:
    order = service.create_order("Илья", "Almaty", [OrderItem("Мышь", 10000, 1)], "NOPE")
    assert order.subtotal == 10000


def test_free_delivery_threshold(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Ноутбук", 50001, 1)])
    assert order.delivery == 0


def test_half_delivery_above_threshold(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Монитор", 31000, 1)])
    assert order.delivery == 350


def test_item_rejects_negative_price() -> None:
    with pytest.raises(ValueError, match="отрицательной"):
        OrderItem("Товар", -1, 1)


def test_item_rejects_zero_quantity() -> None:
    with pytest.raises(ValueError, match="больше нуля"):
        OrderItem("Товар", 100, 0)


def test_empty_customer_is_rejected(service: object) -> None:
    with pytest.raises(ValueError, match="Имя клиента"):
        service.create_order("  ", "Almaty", [OrderItem("Товар", 100, 1)])


def test_empty_items_are_rejected(service: object) -> None:
    with pytest.raises(ValueError, match="хотя бы один"):
        service.create_order("Алия", "Almaty", [])


def test_status_change_is_persisted(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Товар", 100, 1)])
    service.change_status(order.id, OrderStatus.PAID)
    assert service.repository.get(order.id).status is OrderStatus.PAID


def test_missing_order_raises(service: object) -> None:
    with pytest.raises(LookupError, match="не найден"):
        service.change_status("missing", OrderStatus.PAID)


def test_paid_order_cannot_be_cancelled(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Товар", 100, 1)], paid=True)
    with pytest.raises(ValueError, match="Оплаченный"):
        service.cancel_order(order.id)


def test_report_counts_revenue(service: object) -> None:
    service.create_order("Алия", "Almaty", [OrderItem("Товар", 1000, 1)])
    order = service.create_order("Илья", "Astana", [OrderItem("Товар", 2000, 1)])
    service.cancel_order(order.id)
    report = service.report()
    assert report == {"count": 2, "revenue": 1700, "cancelled": 1, "paid": 0}


@pytest.mark.parametrize(("subtotal", "delivery"), [(30000, 700), (50000, 350)])
def test_delivery_boundaries(service: object, subtotal: int, delivery: int) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Товар", subtotal, 1)])
    assert order.delivery == delivery


def test_search_by_customer_ignores_case(service: object) -> None:
    order = service.create_order("Алия", "Almaty", [OrderItem("Товар", 100, 1)])
    assert [found.id for found in service.search_orders("алИ")] == [order.id]
