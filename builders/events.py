from uuid import UUID

from schema.events import OrderCreated, Topic
from testdata.orders import OrderCreatedData


def build_order_created(order: OrderCreatedData) -> OrderCreated:
    return OrderCreated(
        event_type=Topic.ORDER_CREATED,
        order_id=order.order_id,
        event_id=order.event_id,
        occurred_at=order.occurred_at,
        sku=order.sku,
        quantity=order.quantity,
    )


def build_replayed_order_created(event: OrderCreated, *, event_id: UUID | None) -> OrderCreated:
    if event_id is None:
        return event
    return event.model_copy(update={"event_id": event_id})
