# Async Orders Tests

HTTP and Kafka integration tests for Async Orders Lab. Requires Python 3.12, uv and Docker Compose.

## Quick start

Keep both projects in the same directory. From `async-orders-tests` run:

```bash
cd ../async-orders-lab
docker compose up --build --wait
cd ../async-orders-tests
uv sync --frozen
uv run pytest -q
```

The defaults match the lab. To change ports, the Warehouse consumer group or timeouts,
copy [.env.example](.env.example) to `.env`.

## Scenarios

| Service   | Contract                                                                                               | Tests |
|-----------|--------------------------------------------------------------------------------------------------------|------:|
| Orders    | [Create an order and verify the order.created message](tests/orders/test_create_order.py)              |     1 |
| Warehouse | [Check the reservation and remaining stock after order.created](tests/warehouse/test_reservation.py)   |     4 |
| Warehouse | [Verify the stock.reserved or stock.rejected message](tests/warehouse/test_stock_decision.py)          |     4 |
| Warehouse | [Replay an order with the original or a new event ID](tests/warehouse/test_reservation_idempotency.py) |     2 |
| Both      | [Follow the order through both HTTP APIs](tests/orders/test_order_fulfillment.py)                      |     4 |

The [stock cases](testdata/products.py) cover a partial reservation, reserving all remaining units,
insufficient stock and an unknown SKU. Each test uses a unique SKU. Test data stays in the lab.

Select tests by service, level or behavior using [pytest markers](pytest.ini).
End-to-end tests carry both service markers.

```bash
uv run pytest -m "orders and producing"
uv run pytest -m "warehouse and idempotency"
uv run pytest -m integration -n 4
uv run pytest -m e2e
```

## Asynchronous checks

- [Kafka consumers](clients/kafka/consumer.py) capture the end offset of every partition before the action.
  The [expectation fixtures](fixtures/expectations.py) start consumers only for tests that inspect Kafka.
  The [observer](workflows/events.py) correlates by key or payload so a wrong key produces a specific failure.
- HTTP reads repeat only while the [order](workflows/orders.py) is pending or the
  [reservation](workflows/reservations.py) has no decision yet. Allure shows the attempt count and
  final HTTP exchange for each wait. Intermediate requests stay in the logs.
- The first reservation is already visible when the replay starts.
  The [offset observer](workflows/offsets.py) waits for the Warehouse group to commit past the replay
  before the test checks the reservation and stock again.

## Allure report

With the Allure CLI installed, run:

```bash
uv run pytest --alluredir=allure-results --clean-alluredir
allure generate allure-results -o allure-report
allure open allure-report
```

## Code checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
