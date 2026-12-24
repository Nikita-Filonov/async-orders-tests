from enum import StrEnum
from uuid import UUID

from pydantic import AwareDatetime

from schema.base import SKU, BaseSchema, Quantity, RejectionReason


class OrderStatus(StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


class CreateOrderRequest(BaseSchema):
    sku: SKU
    quantity: Quantity


class OrderSchema(BaseSchema):
    id: UUID
    sku: SKU
    quantity: Quantity
    status: OrderStatus
    rejection_reason: RejectionReason | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class OrderResponse(BaseSchema):
    order: OrderSchema
