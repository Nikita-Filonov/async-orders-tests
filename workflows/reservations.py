from http import HTTPStatus
from uuid import UUID

import allure
from httpx import Response

from clients.http.warehouse import WarehouseHTTPClient
from tools.polling import poll_while
from tools.reporting import summarize_http_poll


class ReservationReader:
    def __init__(self, client: WarehouseHTTPClient) -> None:
        self.client = client

    @allure.step("Wait for the warehouse reservation")
    @summarize_http_poll()
    def wait_for_reservation(self, order_id: UUID) -> Response:
        def read(timeout: float) -> Response:
            return self.client.get_reservation(order_id, timeout=timeout)

        def pending(response: Response) -> bool:
            if response.status_code != HTTPStatus.NOT_FOUND:
                return False
            return response.json() == {"detail": "No decision for this order"}

        return poll_while(read, pending, description=f"warehouse reservation for order {order_id}")
