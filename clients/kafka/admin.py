from confluent_kafka import ConsumerGroupTopicPartitions, KafkaException, TopicPartition
from confluent_kafka.admin import AdminClient


class KafkaAdminClient:
    def __init__(self, admin: AdminClient) -> None:
        self.admin = admin

    def committed_offset(self, group_id: str, partition: TopicPartition, timeout: float) -> int:
        request = ConsumerGroupTopicPartitions(group_id, [partition])
        offsets = self.admin.list_consumer_group_offsets([request], request_timeout=timeout)
        result = offsets[group_id].result()
        (committed,) = result.topic_partitions
        if committed.error:
            raise KafkaException(committed.error)
        return committed.offset
