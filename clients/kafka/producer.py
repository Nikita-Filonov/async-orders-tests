from concurrent.futures import Future

from confluent_kafka import KafkaError, KafkaException, Message, Producer

from config import settings
from tools.logger import get_logger
from tools.reporting import attach_message

logger = get_logger(__name__)


class KafkaProducerClient:
    def __init__(self, producer: Producer) -> None:
        self._producer = producer

    def produce(self, topic: str, key: str, value: str) -> Message:
        delivery: Future[Message] = Future()

        def on_delivery(error: KafkaError | None, message: Message) -> None:
            if error is not None:
                delivery.set_exception(KafkaException(error))
            else:
                delivery.set_result(message)

        self._producer.produce(topic, key=key, value=value, on_delivery=on_delivery)
        self._producer.flush(settings.request_timeout_seconds)
        if not delivery.done():
            raise TimeoutError(f"No delivery report for {topic} key={key}")

        message = delivery.result()
        attach_message(message, "Produced")
        logger.info("Produced %s[%s] offset=%s key=%s", topic, message.partition(), message.offset(), key)
        return message
