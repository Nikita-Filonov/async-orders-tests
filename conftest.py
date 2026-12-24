import pytest

pytest.register_assert_rewrite("assertions")

pytest_plugins = (
    "fixtures.expectations",
    "fixtures.http",
    "fixtures.kafka",
    "fixtures.products",
    "fixtures.workflows",
)
