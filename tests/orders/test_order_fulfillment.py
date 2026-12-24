import allure
import pytest

from builders.orders import build_create_order_request
from clients.http.orders import OrdersHTTPClient
from expectations.orders import OrderDecisionExpectation, verify_order_created_response
from expectations.warehouse import ReservationExpectation
from testdata.orders import OrderData
from testdata.products import StockCase


@pytest.mark.regression
@pytest.mark.orders
@pytest.mark.warehouse
@pytest.mark.e2e
@allure.feature("Orders")
@allure.story("Order fulfillment")
class TestOrderFulfillment:
    @pytest.mark.usefixtures("prepare_stock")
    @allure.title("Order, reservation and remaining stock agree [{param_id}]")
    def test_order_fulfillment(
        self,
        sku: str,
        stock_case: StockCase,
        orders_client: OrdersHTTPClient,
        order_decision: OrderDecisionExpectation,
        reservation: ReservationExpectation,
    ) -> None:
        order = OrderData(sku=sku, quantity=stock_case.quantity)
        request = build_create_order_request(order)

        response = orders_client.create_order(request)

        created = verify_order_created_response(response, order)
        order_decision.verify(created.id, order, stock_case.reason)
        reservation.verify(created.id, order, stock_case)
