from http import HTTPStatus
from uuid import UUID

import allure
from httpx import Response

from assertions.base import assert_equal
from assertions.http import assert_http_error, assert_status_code
from clients.http.warehouse import WarehouseHTTPClient
from schema.base import RejectionReason
from schema.warehouse import (
    ProductResponse,
    ProductSchema,
    ReservationResponse,
    ReservationSchema,
    ReservationStatus,
)
from testdata.orders import OrderData
from testdata.products import StockCase
from workflows.reservations import ReservationReader


@allure.step("Verify the created product")
def verify_product_created(response: Response, expected: ProductSchema) -> None:
    assert_status_code(response, HTTPStatus.CREATED)
    product = ProductResponse.model_validate_json(response.content).product
    assert_equal(product.sku, expected.sku, "product SKU")
    assert_equal(product.available, expected.available, "initial stock")


@allure.step("Verify remaining stock")
def verify_stock(response: Response, sku: str, remaining: int | None) -> None:
    if remaining is None:
        assert_http_error(response, HTTPStatus.NOT_FOUND, "Product not found")
        return

    assert_status_code(response, HTTPStatus.OK)
    product = ProductResponse.model_validate_json(response.content).product
    assert_equal(product.sku, sku, "product SKU")
    assert_equal(product.available, remaining, "remaining stock")


@allure.step("Verify the warehouse reservation")
def verify_reservation(
    response: Response, order_id: UUID, expected: OrderData, reason: RejectionReason | None
) -> ReservationSchema:
    assert_status_code(response, HTTPStatus.OK)
    reservation = ReservationResponse.model_validate_json(response.content).reservation
    status = ReservationStatus.RESERVED if reason is None else ReservationStatus.REJECTED

    assert_equal(reservation.order_id, order_id, "reservation order ID")
    assert_equal(reservation.sku, expected.sku, "reservation SKU")
    assert_equal(reservation.quantity, expected.quantity, "reservation quantity")
    assert_equal(reservation.status, status, "reservation status")
    assert_equal(reservation.rejection_reason, reason, "rejection reason")
    return reservation


@allure.step("Verify that replay preserved the original reservation")
def verify_reservation_unchanged(response: Response, original: ReservationSchema) -> None:
    assert_status_code(response, HTTPStatus.OK)
    current = ReservationResponse.model_validate_json(response.content).reservation
    assert_equal(current.order_id, original.order_id, "reservation order ID")
    assert_equal(current.sku, original.sku, "reservation SKU")
    assert_equal(current.quantity, original.quantity, "reservation quantity")
    assert_equal(current.status, original.status, "reservation status")
    assert_equal(current.rejection_reason, original.rejection_reason, "rejection reason")
    assert_equal(current.created_at, original.created_at, "reservation creation time")


class ReservationExpectation:
    def __init__(self, reader: ReservationReader, client: WarehouseHTTPClient) -> None:
        self.reader = reader
        self.client = client

    def verify(self, order_id: UUID, expected: OrderData, case: StockCase) -> None:
        self._verify_decision(order_id, expected, case.reason, case.remaining)

    def verify_reserved(self, order_id: UUID, expected: OrderData, remaining: int) -> ReservationSchema:
        return self._verify_decision(order_id, expected, reason=None, remaining=remaining)

    @allure.step("Verify reservation and remaining stock")
    def _verify_decision(
        self, order_id: UUID, expected: OrderData, reason: RejectionReason | None, remaining: int | None
    ) -> ReservationSchema:
        response = self.reader.wait_for_reservation(order_id)
        reservation = verify_reservation(response, order_id, expected, reason)
        product = self.client.get_product(expected.sku)
        verify_stock(product, expected.sku, remaining)
        return reservation

    @allure.step("Verify that replay left the reservation and stock unchanged")
    def verify_unchanged(self, original: ReservationSchema, remaining: int) -> None:
        response = self.client.get_reservation(original.order_id)
        verify_reservation_unchanged(response, original)
        product = self.client.get_product(original.sku)
        verify_stock(product, original.sku, remaining)
