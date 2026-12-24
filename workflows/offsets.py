import allure
from confluent_kafka import Message, TopicPartition

from clients.kafka.admin import KafkaAdminClient
from tools.polling import poll_while


class OffsetObserver:
    def __init__(self, admin: KafkaAdminClient, group_id: str) -> None:
        self.admin = admin
        self.group_id = group_id

    @allure.step("Wait for the consumer group to commit past the replay")
    def wait_for_commit(self, delivery: Message) -> None:
        topic, index, offset = delivery.topic(), delivery.partition(), delivery.offset()
        if topic is None or index is None or offset is None:
            raise ValueError("Kafka delivery is missing the topic, partition or offset")

        partition = TopicPartition(topic, index)

        def read(timeout: float) -> int:
            return self.admin.committed_offset(self.group_id, partition, timeout)

        def pending(position: int) -> bool:
            return position <= offset

        committed = poll_while(
            read,
            pending,
            description=f"group {self.group_id} to commit past {topic}[{index}] offset {offset}",
        )
        allure.attach(
            f"{self.group_id} {topic}[{index}] replay={offset}, committed={committed}",
            name="Consumer group offsets",
            attachment_type=allure.attachment_type.TEXT,
        )
