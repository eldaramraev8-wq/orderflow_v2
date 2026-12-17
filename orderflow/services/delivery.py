CITY_FEES: dict[str, float] = {
    "Almaty": 700.0,
    "Astana": 1000.0,
    "Shymkent": 900.0,
    "Karaganda": 1100.0,
    "Aktau": 1500.0,
}
FREE_DELIVERY_THRESHOLD = 50_000.0
HALF_DELIVERY_THRESHOLD = 30_000.0
HALF_DELIVERY_MULTIPLIER = 0.5
DEFAULT_DELIVERY_FEE = 2_000.0


def calculate_delivery(city: str, subtotal: float) -> float:
    if subtotal < 0:
        raise ValueError("Сумма заказа не может быть отрицательной")
    if subtotal > FREE_DELIVERY_THRESHOLD:
        return 0.0
    fee = CITY_FEES.get(city, DEFAULT_DELIVERY_FEE)
    if subtotal > HALF_DELIVERY_THRESHOLD:
        return fee * HALF_DELIVERY_MULTIPLIER
    return fee
