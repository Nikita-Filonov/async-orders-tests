# Async Orders Tests

[![Async Orders Tests](https://github.com/Nikita-Filonov/async-orders-tests/actions/workflows/async-orders-tests.yaml/badge.svg?branch=main)](https://github.com/Nikita-Filonov/async-orders-tests/actions/workflows/async-orders-tests.yaml)
[![Allure Report](https://img.shields.io/badge/Allure-Report-8C52FF)](https://nikita-filonov.github.io/async-orders-tests/)

HTTP and Kafka tests for [Async Orders Lab](https://github.com/Nikita-Filonov/async-orders-lab).

## Quick start

Use Python 3.12, uv and Docker Compose v2.22 or newer. Clone the lab alongside this repository
and run both commands from `async-orders-tests`.

```bash
docker compose -f ../async-orders-lab/docker-compose.yaml up --build --wait
uv run --frozen pytest -q
```

For custom service URLs, Kafka settings or timeouts, copy [.env.example](.env.example) to `.env`
and edit the values.

Each test uses a unique SKU. Test data stays in the lab after the run.

## Scenarios

| Service   | Scenario                                                                                           | Tests |
|-----------|----------------------------------------------------------------------------------------------------|------:|
| Orders    | [Create an order and check `order.created`](tests/orders/test_create_order.py)                     |     1 |
| Warehouse | [Check the reservation and remaining stock](tests/warehouse/test_reservation.py)                   |     4 |
| Warehouse | [Check `stock.reserved` or `stock.rejected`](tests/warehouse/test_stock_decision.py)               |     4 |
| Warehouse | [Replay an order with the same or a new event ID](tests/warehouse/test_reservation_idempotency.py) |     2 |
| Both      | [Verify order fulfillment through both HTTP APIs](tests/orders/test_order_fulfillment.py)          |     4 |

The [stock cases](testdata/products.py) cover orders that leave stock available, reserve all remaining units,
exceed available stock or reference an unknown SKU.

Filter by [pytest markers](pytest.ini). End-to-end tests carry both `orders` and `warehouse`.

```bash
uv run pytest -m "orders and producing"
uv run pytest -m "warehouse and idempotency"
uv run pytest -m integration -n 4
uv run pytest -m e2e
```

## Asynchronous checks

- [Kafka consumers](clients/kafka/consumer.py) record each partition's end offset before the test triggers
  an event. The [observer](workflows/events.py) can also match the order ID in the payload, so the test
  can report an incorrect Kafka key.
- HTTP tests repeat reads only while the [order](workflows/orders.py) is `PENDING` or the
  [reservation](workflows/reservations.py) has no decision yet.
- Replay tests [wait for Warehouse to commit past the replay offset](workflows/offsets.py).
  Reading stock earlier could miss a second deduction.

## GitHub Actions

The [workflow](.github/workflows/async-orders-tests.yaml) runs the full suite on pull requests and pushes
to `main`. Use **Run workflow** to select a pytest marker. Each run starts a fresh copy of the lab.

Full runs on `main` publish the [Allure report](https://nikita-filonov.github.io/async-orders-tests/)
even when tests fail. Download `allure-results` from the run artifacts, or `lab-logs` if startup or tests fail.

## Local Allure report (CLI 3)

```bash
uv run pytest --alluredir=allure-results --clean-alluredir
allure generate allure-results --open
```

## Code checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
```
