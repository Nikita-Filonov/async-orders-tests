from uuid import UUID

import allure
from httpx import Response

from clients.http.base import HTTPClient
from schema.warehouse import ProductSchema


class WarehouseHTTPClient(HTTPClient):
    @allure.step("Create product")
    def create_product(self, product: ProductSchema) -> Response:
        return self.post("products", product)

    @allure.step("Read stock")
    def get_product(self, sku: str) -> Response:
        return self.get(f"products/{sku}")

    def get_reservation(self, order_id: UUID, *, timeout: float | None = None) -> Response:
        return self.get(f"reservations/{order_id}", timeout=timeout)
