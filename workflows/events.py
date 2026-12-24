import json
from time import monotonic
from uuid import UUID

import allure
from confluent_kafka import Message

from clients.kafka.consumer import KafkaConsumerClient
from config import settings
from tools.reporting import attach_message


def _matches_order(message: Message, order_id: str) -> bool:
    # Keep a broken key or a broken payload visible to the contract checks.
    if message.key() == order_id.encode():
        return True
    try:
        payload = json.loads(message.value() or b"")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False
    return isinstance(payload, dict) and payload.get("order_id") == order_id


class OrderEventObserver:
    def __init__(self, consumer: KafkaConsumerClient) -> None:
        self.consumer = consumer

    @allure.step("Wait for order.created")
    def wait_for_order_created(self, order_id: UUID) -> Message:
        return self._wait_for_event(order_id)

    @allure.step("Wait for stock.reserved or stock.rejected")
    def wait_for_stock_decision(self, order_id: UUID) -> Message:
        return self._wait_for_event(order_id)

    def _wait_for_event(self, order_id: UUID) -> Message:
        deadline = monotonic() + settings.wait_timeout_seconds
        skipped = 0
        while (remaining := deadline - monotonic()) > 0:
            message = self.consumer.poll(remaining)
            if message is None:
                break
            if _matches_order(message, str(order_id)):
                attach_message(message, "Received")
                return message
            skipped += 1

        raise TimeoutError(
            f"No event for order {order_id} in {settings.wait_timeout_seconds:g}s. "
            f"Skipped {skipped} unrelated messages. Consumer positions: {self.consumer.positions()}"
        )
