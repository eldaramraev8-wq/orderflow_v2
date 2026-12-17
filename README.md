# OrderFlow

Консольный сервис заказов: скидки, доставка, статусы, отчёт, хранение в JSON.

## Установка и запуск

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
python main.py
```

## Проверки

```bash
ruff check .
ruff format --check .
pytest -q
radon cc orderflow -s -a
pylint orderflow main.py
sh scripts/install-hooks.sh
```

## Метрики

| Метрика | Было (v1) | Стало (v2) |
|---|---|---|
| Предупреждения Ruff (E, F, I, UP, B, SIM, C90) | 18 | 0 |
| Замечания Pylint (без проверок docstring) | 21 | 3 |
| Максимальная цикломатическая сложность (radon) | 28 (D) | 7 (B) |
| Python-модулей приложения | 1 | 10 |
| Тестов | 0 | 185 |

## Архитектура

- `orderflow/models`: dataclass-модели и статусы.
- `orderflow/services`: бизнес-логика, скидки (Strategy), доставка.
- `orderflow/storage`: протокол репозитория и JSON-реализация.
- `orderflow/cli.py`: ввод и вывод, диспетчеризация команд через словарь.
- `v1/legacy.py`: исходная версия.

## Намеренные отличия от v1

- Пустые имя клиента, город и название товара отклоняются.
- ID заказа — строка из UUID вместо случайного числа.
- Повреждённый файл заказов вызывает ошибку, а не заменяется пустым списком.
- Данные хранятся в `data/orders.json`, поле `qty` переименовано в `quantity`.
- Интерфейс переведён на русский.

Проект не является веб-сервисом, поэтому E2E-тесты Playwright не используются.
