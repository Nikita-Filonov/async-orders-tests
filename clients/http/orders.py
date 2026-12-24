from uuid import UUID

import allure
from httpx import Response

from clients.http.base import HTTPClient
from schema.orders import CreateOrderRequest


class OrdersHTTPClient(HTTPClient):
    @allure.step("Create order")
    def create_order(self, request: CreateOrderRequest) -> Response:
        return self.post("orders", request)

    def get_order(self, order_id: UUID, *, timeout: float | None = None) -> Response:
        return self.get(f"orders/{order_id}", timeout=timeout)
