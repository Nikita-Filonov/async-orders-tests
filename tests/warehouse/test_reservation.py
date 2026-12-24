import allure
import pytest

from builders.events import build_order_created
from clients.kafka.orders import OrdersKafkaProducer
from expectations.warehouse import ReservationExpectation
from testdata.orders import OrderCreatedData
from testdata.products import StockCase


@pytest.mark.regression
@pytest.mark.warehouse
@pytest.mark.integration
@pytest.mark.consuming
@allure.feature("Warehouse")
@allure.story("Stock reservation")
class TestReservation:
    @pytest.mark.usefixtures("prepare_stock")
    @allure.title("Warehouse records the reservation and updates stock [{param_id}]")
    def test_reservation(
        self,
        sku: str,
        stock_case: StockCase,
        orders_producer: OrdersKafkaProducer,
        reservation: ReservationExpectation,
    ) -> None:
        order = OrderCreatedData(sku=sku, quantity=stock_case.quantity)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)

        reservation.verify(event.order_id, order, stock_case)
