from collections.abc import Iterator
from uuid import UUID, uuid4

import pytest
from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient

from clients.kafka.admin import KafkaAdminClient
from clients.kafka.consumer import KafkaConsumerClient, open_consumer
from clients.kafka.orders import OrdersKafkaProducer
from config import settings
from schema.events import Topic


@pytest.fixture(scope="session")
def orders_producer() -> Iterator[OrdersKafkaProducer]:
    producer = Producer(
        {
            "bootstrap.servers": settings.kafka_bootstrap_servers,
            "enable.idempotence": True,
            "message.timeout.ms": int(settings.request_timeout_seconds * 1000),
        }
    )
    try:
        yield OrdersKafkaProducer(producer)
    finally:
        producer.close()


@pytest.fixture
def orders_consumer() -> Iterator[KafkaConsumerClient]:
    with open_consumer(Topic.ORDER_CREATED) as consumer:
        yield KafkaConsumerClient(consumer)


@pytest.fixture
def warehouse_consumer() -> Iterator[KafkaConsumerClient]:
    with open_consumer(Topic.STOCK_RESERVED, Topic.STOCK_REJECTED) as consumer:
        yield KafkaConsumerClient(consumer)


@pytest.fixture(scope="session")
def kafka_admin() -> KafkaAdminClient:
    return KafkaAdminClient(AdminClient({"bootstrap.servers": settings.kafka_bootstrap_servers}))


@pytest.fixture(params=[False, True], ids=["same-event", "new-event-id"])
def replay_event_id(request: pytest.FixtureRequest) -> UUID | None:
    return uuid4() if request.param else None
