from confluent_kafka import Message

from schema.events import StockDecision, StockRejected, StockReserved, Topic


def decode_stock_decision(message: Message) -> StockDecision:
    payload = message.value() or b""
    match message.topic():
        case Topic.STOCK_RESERVED:
            return StockReserved.model_validate_json(payload)
        case Topic.STOCK_REJECTED:
            return StockRejected.model_validate_json(payload)
        case _:
            raise ValueError(f"Unexpected stock decision topic: {message.topic()}")
