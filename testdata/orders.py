from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(frozen=True)
class OrderData:
    sku: str
    quantity: int


@dataclass(frozen=True)
class OrderCreatedData(OrderData):
    order_id: UUID = field(default_factory=uuid4)
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
