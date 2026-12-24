from uuid import UUID

import allure
from confluent_kafka import Message

from assertions.base import assert_equal, assert_not_equal
from assertions.kafka import assert_message_metadata
from clients.kafka.orders import decode_order_created
from clients.kafka.warehouse import decode_stock_decision
from schema.base import RejectionReason
from schema.events import OrderCreated, StockRejected, Topic
from testdata.orders import OrderData
from workflows.events import OrderEventObserver


@allure.step("Verify the order.created message")
def verify_order_created_message(message: Message, expected: OrderData, order_id: UUID) -> None:
    assert_message_metadata(message, Topic.ORDER_CREATED, str(order_id).encode())
    event = decode_order_created(message)
    assert_equal(event.event_type, Topic.ORDER_CREATED, "event type")
    assert_equal(event.order_id, order_id, "order ID")
    assert_equal(event.sku, expected.sku, "order SKU")
    assert_equal(event.quantity, expected.quantity, "order quantity")


@allure.step("Verify the stock decision message")
def verify_stock_decision_message(
    message: Message, source: OrderCreated, reason: RejectionReason | None
) -> None:
    topic = Topic.STOCK_RESERVED if reason is None else Topic.STOCK_REJECTED
    assert_message_metadata(message, topic, str(source.order_id).encode())
    event = decode_stock_decision(message)
    assert_equal(event.event_type, topic, "event type")
    assert_not_equal(event.event_id, source.event_id, "event ID")
    assert_equal(event.order_id, source.order_id, "order ID")
    assert_equal(event.sku, source.sku, "order SKU")
    assert_equal(event.quantity, source.quantity, "order quantity")
    if isinstance(event, StockRejected):
        assert_equal(event.reason, reason, "rejection reason")


class StockDecisionExpectation:
    def __init__(self, events: OrderEventObserver) -> None:
        self.events = events

    @allure.step("Verify publication of the stock decision")
    def verify(self, source: OrderCreated, reason: RejectionReason | None) -> None:
        message = self.events.wait_for_stock_decision(source.order_id)
        verify_stock_decision_message(message, source, reason)
