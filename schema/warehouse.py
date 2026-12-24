from enum import StrEnum
from uuid import UUID

from pydantic import AwareDatetime, Field

from schema.base import SKU, BaseSchema, Quantity, RejectionReason


class ReservationStatus(StrEnum):
    RESERVED = "RESERVED"
    REJECTED = "REJECTED"


class ProductSchema(BaseSchema):
    sku: SKU
    available: int = Field(ge=0, le=1_000_000)


class ProductResponse(BaseSchema):
    product: ProductSchema


class ReservationSchema(BaseSchema):
    order_id: UUID
    sku: SKU
    quantity: Quantity
    status: ReservationStatus
    rejection_reason: RejectionReason | None
    created_at: AwareDatetime


class ReservationResponse(BaseSchema):
    reservation: ReservationSchema
