from confluent_kafka import Message

from assertions.base import assert_equal


def assert_message_metadata(message: Message, topic: str, key: bytes) -> None:
    assert_equal(message.topic(), topic, "Kafka topic")
    assert_equal(message.key(), key, "Kafka message key")
