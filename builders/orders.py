from schema.orders import CreateOrderRequest
from testdata.orders import OrderData


def build_create_order_request(order: OrderData) -> CreateOrderRequest:
    return CreateOrderRequest(sku=order.sku, quantity=order.quantity)
