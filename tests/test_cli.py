import pytest

from orderflow.cli import main
from orderflow.services import OrderService


def test_create_order_from_menu(
    service: OrderService, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["1", "Алия", "Almaty", "Мышь", "1000", "1", "", "n", "9", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    main(service)
    output = capsys.readouterr().out
    assert "Итого: 1700" in output
    assert "Неизвестная команда" in output
