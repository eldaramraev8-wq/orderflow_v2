from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from orderflow.models import OrderItem


class DiscountStrategy(Protocol):
    label: str

    def apply(self, amount: float) -> float: ...


@dataclass(frozen=True, slots=True)
class PercentageDiscount:
    multiplier: float
    label: str

    def apply(self, amount: float) -> float:
        return amount * self.multiplier


NO_DISCOUNT: DiscountStrategy = PercentageDiscount(1.0, "No discount")

DISCOUNTS: dict[str, DiscountStrategy] = {
    "WELCOME": PercentageDiscount(0.90, "Welcome discount"),
    "SAVE15": PercentageDiscount(0.85, "Save fifteen"),
    "VIP": PercentageDiscount(0.80, "VIP discount"),
    "STUDENT": PercentageDiscount(0.95, "Student discount"),
    "BLACKFRIDAY": PercentageDiscount(0.70, "Black Friday"),
}


def get_discount(promo_code: str | None) -> DiscountStrategy:
    return DISCOUNTS.get(promo_code or "", NO_DISCOUNT)


def calculate_subtotal(items: Iterable[OrderItem], promo_code: str | None = None) -> float:
    return get_discount(promo_code).apply(sum(item.line_total for item in items))
