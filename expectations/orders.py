from http import HTTPStatus
from uuid import UUID

import allure
from httpx import Response

from assertions.base import assert_equal, assert_not_before
from assertions.http import assert_status_code
from expectations.events import verify_order_created_message
from schema.base import RejectionReason
from schema.orders import OrderResponse, OrderSchema, OrderStatus
from testdata.orders import OrderData
from workflows.events import OrderEventObserver
from workflows.orders import OrderReader


def _verify_order_item(order: OrderSchema, expected: OrderData) -> None:
    assert_equal(order.sku, expected.sku, "order SKU")
    assert_equal(order.quantity, expected.quantity, "order quantity")


@allure.step("Verify the new order")
def verify_order_created_response(response: Response, expected: OrderData) -> OrderSchema:
    assert_status_code(response, HTTPStatus.CREATED)
    order = OrderResponse.model_validate_json(response.content).order
    _verify_order_item(order, expected)
    assert_equal(order.status, OrderStatus.PENDING, "order status")
    assert_equal(order.rejection_reason, None, "rejection reason")
    return order


@allure.step("Verify the final order decision")
def verify_order_decision(
    response: Response, order_id: UUID, expected: OrderData, reason: RejectionReason | None
) -> None:
    assert_status_code(response, HTTPStatus.OK)
    order = OrderResponse.model_validate_json(response.content).order
    status = OrderStatus.CONFIRMED if reason is None else OrderStatus.REJECTED

    assert_equal(order.id, order_id, "order ID")
    _verify_order_item(order, expected)
    assert_equal(order.status, status, "order status")
    assert_equal(order.rejection_reason, reason, "rejection reason")
    assert_not_before(order.updated_at, order.created_at, "order update time")


class OrderCreationExpectation:
    def __init__(self, events: OrderEventObserver) -> None:
        self.events = events

    @allure.step("Verify order creation and publication")
    def verify_with_event(self, response: Response, expected: OrderData) -> None:
        created = verify_order_created_response(response, expected)
        message = self.events.wait_for_order_created(created.id)
        verify_order_created_message(message, expected, created.id)


class OrderDecisionExpectation:
    def __init__(self, reader: OrderReader) -> None:
        self.reader = reader

    @allure.step("Verify order fulfillment")
    def verify(self, order_id: UUID, expected: OrderData, reason: RejectionReason | None) -> None:
        response = self.reader.wait_for_decision(order_id)
        verify_order_decision(response, order_id, expected, reason)
