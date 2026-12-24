from datetime import datetime
from typing import Any

import allure

from tools.logger import get_logger

logger = get_logger(__name__)


def assert_equal(actual: Any, expected: Any, name: str) -> None:
    with allure.step(f"Check that {name} equals {expected}"):
        logger.info("Check %s: expected %r, got %r", name, expected, actual)
        assert actual == expected, f"Incorrect {name}. Expected {expected!r}, got {actual!r}"


def assert_not_equal(actual: Any, unexpected: Any, name: str) -> None:
    with allure.step(f"Check that {name} differs from {unexpected}"):
        assert actual != unexpected, f"Unexpected {name}. Both values are {actual!r}"


def assert_not_before(actual: datetime, reference: datetime, name: str) -> None:
    with allure.step(f"Check that {name} is not earlier than {reference}"):
        assert actual >= reference, f"Incorrect {name}. Expected at least {reference}, got {actual}"
