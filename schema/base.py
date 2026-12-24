from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

SKU = Annotated[str, Field(pattern=r"^[A-Z0-9][A-Z0-9_-]{0,63}$")]
Quantity = Annotated[int, Field(ge=1, le=1_000_000)]


class RejectionReason(StrEnum):
    INSUFFICIENT_STOCK = "INSUFFICIENT_STOCK"
    UNKNOWN_SKU = "UNKNOWN_SKU"


class BaseSchema(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
