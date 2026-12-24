import pytest

from clients.http.orders import OrdersHTTPClient
from clients.http.warehouse import WarehouseHTTPClient
from clients.kafka.admin import KafkaAdminClient
from clients.kafka.consumer import KafkaConsumerClient
from config import settings
from workflows.events import OrderEventObserver
from workflows.offsets import OffsetObserver
from workflows.orders import OrderReader
from workflows.reservations import ReservationReader


@pytest.fixture
def order_reader(orders_client: OrdersHTTPClient) -> OrderReader:
    return OrderReader(orders_client)


@pytest.fixture
def reservation_reader(warehouse_client: WarehouseHTTPClient) -> ReservationReader:
    return ReservationReader(warehouse_client)


@pytest.fixture
def order_events(orders_consumer: KafkaConsumerClient) -> OrderEventObserver:
    return OrderEventObserver(orders_consumer)


@pytest.fixture
def stock_events(warehouse_consumer: KafkaConsumerClient) -> OrderEventObserver:
    return OrderEventObserver(warehouse_consumer)


@pytest.fixture
def warehouse_offsets(kafka_admin: KafkaAdminClient) -> OffsetObserver:
    return OffsetObserver(kafka_admin, settings.warehouse_group_id)
