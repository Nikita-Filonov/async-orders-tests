import pytest

from clients.http.warehouse import WarehouseHTTPClient
from expectations.events import StockDecisionExpectation
from expectations.orders import OrderCreationExpectation, OrderDecisionExpectation
from expectations.warehouse import ReservationExpectation
from workflows.events import OrderEventObserver
from workflows.orders import OrderReader
from workflows.reservations import ReservationReader


@pytest.fixture
def order_creation(order_events: OrderEventObserver) -> OrderCreationExpectation:
    return OrderCreationExpectation(order_events)


@pytest.fixture
def order_decision(order_reader: OrderReader) -> OrderDecisionExpectation:
    return OrderDecisionExpectation(order_reader)


@pytest.fixture
def reservation(
    reservation_reader: ReservationReader, warehouse_client: WarehouseHTTPClient
) -> ReservationExpectation:
    return ReservationExpectation(reservation_reader, warehouse_client)


@pytest.fixture
def stock_decision(stock_events: OrderEventObserver) -> StockDecisionExpectation:
    return StockDecisionExpectation(stock_events)
