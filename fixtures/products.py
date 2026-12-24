from operator import attrgetter

import pytest
from faker import Faker

from clients.http.warehouse import WarehouseHTTPClient
from expectations.warehouse import verify_product_created
from schema.warehouse import ProductSchema
from testdata.products import STOCK_CASES, StockCase

fake = Faker()


def _create_product(client: WarehouseHTTPClient, sku: str, available: int) -> ProductSchema:
    product = ProductSchema(sku=sku, available=available)
    response = client.create_product(product)
    verify_product_created(response, product)
    return product


@pytest.fixture
def sku() -> str:
    return f"PHONE-{fake.uuid4().upper()}"


@pytest.fixture
def product(sku: str, warehouse_client: WarehouseHTTPClient) -> ProductSchema:
    return _create_product(warehouse_client, sku, available=10)


@pytest.fixture(params=STOCK_CASES, ids=attrgetter("name"))
def stock_case(request: pytest.FixtureRequest) -> StockCase:
    return request.param


@pytest.fixture
def prepare_stock(sku: str, stock_case: StockCase, warehouse_client: WarehouseHTTPClient) -> None:
    if stock_case.initial is not None:
        _create_product(warehouse_client, sku, stock_case.initial)
