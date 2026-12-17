import importlib.util
from pathlib import Path

import pytest

from orderflow.models import OrderItem
from orderflow.services import OrderService

LEGACY_PATH = Path(__file__).parents[1] / "v1" / "legacy.py"


@pytest.fixture
def legacy(tmp_path: Path) -> object:
    spec = importlib.util.spec_from_file_location("legacy", LEGACY_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.DATA_FILE = str(tmp_path / "legacy.json")
    return module


@pytest.mark.parametrize("price", [0, 999.99, 30000, 30001, 50000, 50001, 70000])
@pytest.mark.parametrize("promo", [None, "WELCOME", "SAVE15", "VIP", "welcome", "NOPE"])
@pytest.mark.parametrize("city", ["Almaty", "Aktau", "almaty", "Oral"])
def test_totals_match_v1(
    legacy: object, service: OrderService, price: float, promo: str | None, city: str
) -> None:
    old = legacy.add_order("Алия", [{"name": "x", "price": price, "qty": 1}], city, promo)
    new = service.create_order("Алия", city, [OrderItem("x", price, 1)], promo)
    assert (new.subtotal, new.delivery, new.total) == (
        old["subtotal"],
        old["delivery"],
        old["total"],
    )
