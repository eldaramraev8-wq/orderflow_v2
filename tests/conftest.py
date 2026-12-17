import pytest

from orderflow.services import OrderService
from orderflow.storage import JsonOrderRepository


@pytest.fixture
def service(tmp_path: object) -> OrderService:
    return OrderService(JsonOrderRepository(tmp_path / "orders.json"))
