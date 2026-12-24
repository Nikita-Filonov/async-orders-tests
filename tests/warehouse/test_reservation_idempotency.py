from uuid import UUID

import allure
import pytest

from builders.events import build_order_created, build_replayed_order_created
from clients.kafka.orders import OrdersKafkaProducer
from expectations.warehouse import ReservationExpectation
from schema.warehouse import ProductSchema
from testdata.orders import OrderCreatedData
from workflows.offsets import OffsetObserver


@pytest.mark.regression
@pytest.mark.warehouse
@pytest.mark.integration
@pytest.mark.consuming
@pytest.mark.idempotency
@allure.feature("Warehouse")
@allure.story("Reservation idempotency")
class TestReservationIdempotency:
    @allure.title("Replaying an order reserves stock only once [{param_id}]")
    def test_replay_order_created(
        self,
        product: ProductSchema,
        replay_event_id: UUID | None,
        orders_producer: OrdersKafkaProducer,
        reservation: ReservationExpectation,
        warehouse_offsets: OffsetObserver,
    ) -> None:
        order = OrderCreatedData(sku=product.sku, quantity=3)
        event = build_order_created(order)

        orders_producer.publish_order_created(event)
        original = reservation.verify_reserved(event.order_id, order, remaining=7)

        replay = build_replayed_order_created(event, event_id=replay_event_id)
        delivery = orders_producer.publish_order_created(replay)

        warehouse_offsets.wait_for_commit(delivery)
        reservation.verify_unchanged(original, remaining=7)
