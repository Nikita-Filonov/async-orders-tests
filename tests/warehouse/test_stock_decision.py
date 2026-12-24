import allure
import pytest

from builders.events import build_order_created
from clients.kafka.orders import OrdersKafkaProducer
from expectations.events import StockDecisionExpectation
from testdata.orders import OrderCreatedData
from testdata.products import StockCase


@pytest.mark.regression
@pytest.mark.warehouse
@pytest.mark.integration
@pytest.mark.processing
@allure.feature("Warehouse")
@allure.story("Stock decision")
class TestStockDecision:
    @pytest.mark.usefixtures("prepare_stock")
    @allure.title("Warehouse publishes the stock decision [{param_id}]")
    def test_stock_decision(
        self,
        sku: str,
        stock_case: StockCase,
        orders_producer: OrdersKafkaProducer,
        stock_decision: StockDecisionExpectation,
    ) -> None:
        order = OrderCreatedData(sku=sku, quantity=stock_case.quantity)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)

        stock_decision.verify(event, reason=stock_case.reason)
