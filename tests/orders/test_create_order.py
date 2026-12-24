import allure
import pytest

from builders.orders import build_create_order_request
from clients.http.orders import OrdersHTTPClient
from expectations.orders import OrderCreationExpectation
from testdata.orders import OrderData


@pytest.mark.regression
@pytest.mark.orders
@pytest.mark.integration
@pytest.mark.producing
@allure.feature("Orders")
@allure.story("Create order")
class TestCreateOrder:
    @allure.title("Creating an order publishes order.created")
    def test_create_order(
        self, sku: str, orders_client: OrdersHTTPClient, order_creation: OrderCreationExpectation
    ) -> None:
        order = OrderData(sku=sku, quantity=6)
        request = build_create_order_request(order)

        response = orders_client.create_order(request)

        order_creation.verify_with_event(response, order)
