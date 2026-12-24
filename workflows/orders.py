from http import HTTPStatus
from uuid import UUID

import allure
from httpx import Response

from clients.http.orders import OrdersHTTPClient
from schema.orders import OrderResponse, OrderStatus
from tools.polling import poll_while
from tools.reporting import summarize_http_poll


class OrderReader:
    def __init__(self, client: OrdersHTTPClient) -> None:
        self.client = client

    @allure.step("Wait for the final order decision")
    @summarize_http_poll()
    def wait_for_decision(self, order_id: UUID) -> Response:
        def read(timeout: float) -> Response:
            return self.client.get_order(order_id, timeout=timeout)

        def pending(response: Response) -> bool:
            if response.status_code != HTTPStatus.OK:
                return False
            order = OrderResponse.model_validate_json(response.content).order
            return order.id == order_id and order.status == OrderStatus.PENDING

        return poll_while(read, pending, description=f"order {order_id} to leave PENDING")
