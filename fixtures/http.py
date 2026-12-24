from collections.abc import Iterator

import pytest

from clients.http.base import build_http_client
from clients.http.orders import OrdersHTTPClient
from clients.http.warehouse import WarehouseHTTPClient
from config import settings


@pytest.fixture(scope="session")
def orders_client() -> Iterator[OrdersHTTPClient]:
    with build_http_client(settings.orders_base_url) as client:
        yield OrdersHTTPClient(client)


@pytest.fixture(scope="session")
def warehouse_client() -> Iterator[WarehouseHTTPClient]:
    with build_http_client(settings.warehouse_base_url) as client:
        yield WarehouseHTTPClient(client)
