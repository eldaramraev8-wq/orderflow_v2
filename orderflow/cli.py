from collections.abc import Callable

from orderflow.models import Order, OrderItem, OrderStatus
from orderflow.services import OrderService
from orderflow.services.pricing import get_discount
from orderflow.storage import JsonOrderRepository

MENU = (
    "\n1. Создать заказ\n2. Список заказов\n3. Найти заказ\n4. Отменить заказ\n"
    "5. Изменить статус\n6. Отчёт\n7. Поиск\n0. Выход"
)
SEPARATOR = "=" * 40


def format_order(order: Order) -> str:
    items = [f"  {item.name} {item.quantity} x {item.price}" for item in order.items]
    return "\n".join(
        [
            SEPARATOR,
            f"Заказ {order.id}",
            f"Клиент: {order.customer}",
            f"Город: {order.city}",
            f"Статус: {order.status.value}",
            "Товары:",
            *items,
            f"Сумма: {order.subtotal}",
            f"Доставка: {order.delivery}",
            f"Итого: {order.total}",
            f"Скидка: {get_discount(order.promo_code).label}",
            f"Создан: {order.created_at}",
            SEPARATOR,
        ]
    )


def create(service: OrderService) -> None:
    customer = input("Клиент: ")
    city = input("Город: ")
    item = OrderItem(input("Товар: "), float(input("Цена: ")), int(input("Количество: ")))
    promo = input("Промокод: ").strip()
    paid = input("Оплачен? y/n: ") == "y"
    print(format_order(service.create_order(customer, city, [item], promo, paid)))


def show_all(service: OrderService) -> None:
    for order in service.list_orders():
        print(format_order(order))


def find(service: OrderService) -> None:
    order = service.find_order(input("ID заказа: ").strip())
    print(format_order(order) if order else "Заказ не найден")


def cancel(service: OrderService) -> None:
    service.cancel_order(input("ID заказа: ").strip())
    print("Заказ отменён")


def change_status(service: OrderService) -> None:
    order_id = input("ID заказа: ").strip()
    options = "/".join(status.value for status in OrderStatus)
    service.change_status(order_id, OrderStatus(input(f"Статус ({options}): ").strip()))
    print("Статус обновлён")


def report(service: OrderService) -> None:
    print(service.report())


def search(service: OrderService) -> None:
    for order in service.search_orders(input("Запрос: ")):
        print(format_order(order))


COMMANDS: dict[str, Callable[[OrderService], None]] = {
    "1": create,
    "2": show_all,
    "3": find,
    "4": cancel,
    "5": change_status,
    "6": report,
    "7": search,
}


def main(service: OrderService | None = None) -> None:
    service = service or OrderService(JsonOrderRepository())
    while True:
        print(MENU)
        choice = input("Выберите действие: ").strip()
        if choice == "0":
            return
        command = COMMANDS.get(choice)
        if command is None:
            print("Неизвестная команда")
            continue
        try:
            command(service)
        except (ValueError, LookupError) as error:
            print(f"Ошибка: {error}")
