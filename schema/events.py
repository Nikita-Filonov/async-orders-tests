from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime

from schema.base import SKU, BaseSchema, Quantity, RejectionReason


class Topic(StrEnum):
    ORDER_CREATED = "order.created"
    STOCK_RESERVED = "stock.reserved"
    STOCK_REJECTED = "stock.rejected"


class OrderEvent(BaseSchema):
    order_id: UUID
    event_id: UUID
    occurred_at: AwareDatetime
    sku: SKU
    quantity: Quantity


class OrderCreated(OrderEvent):
    event_type: Literal[Topic.ORDER_CREATED]


class StockReserved(OrderEvent):
    event_type: Literal[Topic.STOCK_RESERVED]


class StockRejected(OrderEvent):
    event_type: Literal[Topic.STOCK_REJECTED]
    reason: RejectionReason


type StockDecision = StockReserved | StockRejected
