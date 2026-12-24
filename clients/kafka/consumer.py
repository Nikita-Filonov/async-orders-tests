from collections.abc import Iterator
from contextlib import contextmanager
from uuid import uuid4

import allure
from confluent_kafka import Consumer, KafkaException, Message, TopicPartition

from config import settings
from tools.logger import get_logger

logger = get_logger(__name__)


@contextmanager
def open_consumer(*topics: str) -> Iterator[Consumer]:
    consumer = Consumer(
        {
            "bootstrap.servers": settings.kafka_bootstrap_servers,
            "group.id": f"orders-tests-{uuid4()}",
            "enable.auto.commit": False,
            "enable.auto.offset.store": False,
            "allow.auto.create.topics": False,
        }
    )
    try:
        with allure.step(f"Start consumer for {', '.join(topics)}"):
            consumer.assign(_starting_offsets(consumer, topics))
        yield consumer
    finally:
        consumer.close()


def _starting_offsets(consumer: Consumer, topics: tuple[str, ...]) -> list[TopicPartition]:
    """Snapshot every partition before the action. Resolving 'latest' on first poll can miss the event."""
    timeout = settings.request_timeout_seconds
    metadata = consumer.list_topics(timeout=timeout)
    offsets = []
    for topic in topics:
        info = metadata.topics.get(topic)
        if not info or info.error or not info.partitions:
            raise RuntimeError(f"Kafka topic is unavailable: {topic}")
        for partition in info.partitions:
            _, high = consumer.get_watermark_offsets(TopicPartition(topic, partition), timeout=timeout)
            offsets.append(TopicPartition(topic, partition, high))

    allure.attach(str(offsets), name="Kafka starting offsets", attachment_type=allure.attachment_type.TEXT)
    return offsets


class KafkaConsumerClient:
    def __init__(self, consumer: Consumer) -> None:
        self.consumer = consumer

    def poll(self, timeout: float) -> Message | None:
        message = self.consumer.poll(timeout)
        if message is not None:
            if message.error():
                raise KafkaException(message.error())
            logger.info("Read %s[%s] offset=%s", message.topic(), message.partition(), message.offset())
        return message

    def positions(self) -> list[TopicPartition]:
        return self.consumer.position(self.consumer.assignment())
