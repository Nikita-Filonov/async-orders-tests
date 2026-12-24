import allure
from confluent_kafka import Message

from clients.kafka.producer import KafkaProducerClient
from schema.events import OrderCreated, Topic


class OrdersKafkaProducer(KafkaProducerClient):
    @allure.step("Publish order.created")
    def publish_order_created(self, event: OrderCreated) -> Message:
        return self.produce(Topic.ORDER_CREATED, key=str(event.order_id), value=event.model_dump_json())


def decode_order_created(message: Message) -> OrderCreated:
    return OrderCreated.model_validate_json(message.value() or b"")
