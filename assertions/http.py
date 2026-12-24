from http import HTTPStatus

import allure
from httpx import Response

from assertions.base import assert_equal


def assert_status_code(response: Response, expected: HTTPStatus) -> None:
    with allure.step(f"Check HTTP status code {expected.value}"):
        assert response.status_code == expected, (
            f"{response.request.method} {response.request.url} expected {expected.value}, "
            f"got {response.status_code}. Body: {response.text}"
        )


@allure.step("Check HTTP error response")
def assert_http_error(response: Response, status: HTTPStatus, detail: str) -> None:
    assert_status_code(response, status)
    assert_equal(response.json(), {"detail": detail}, "error response")
