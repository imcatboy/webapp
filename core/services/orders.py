from typing import List, Optional

from core.models import Order, OrderItem, TelegramUser
from core.services.cart import get_cart, clear_cart
from core.exceptions import NotEnoughStockError
from core.models.users import OrderStatus


async def create_order(user: TelegramUser, full_name: str, address: str) -> Order:
    cart = await get_cart(user)
    order_items = []
    order = Order(user=user, full_name=full_name, address=address)
    await order.asave()

    for item in cart:
        if item.quantity > item.product.count:
            raise NotEnoughStockError(item.product, item.quantity)

        item.product.count -= item.quantity
        await item.product.asave()
        order_items.append(
            OrderItem(
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
                order=order,
            )
        )

    await OrderItem.objects.abulk_create(order_items)
    await clear_cart(user)
    return order


async def get_orders(
    user: TelegramUser, offset: Optional[int] = None, limit: Optional[int] = None
) -> List[Order]:

    query = Order.objects.prefetch_related("orderitem_set__product__images").filter(user=user)

    if offset and limit:
        query = query[offset : offset + limit]

    return [order async for order in query]


async def get_active_orders() -> List[Order]:
    return [
        order
        async for order in Order.objects.prefetch_related(
            "orderitem_set__product__images"
        ).filter(status__in=[OrderStatus.CONFIRMED, OrderStatus.SHIPPED])
    ]


async def get_order_by_status(user: TelegramUser, status: OrderStatus) -> Order:
    return await Order.objects.prefetch_related("orderitem_set__product__images").aget(
        user=user, status=status
    )


async def update_order_status(order: Order, status: OrderStatus) -> Order:
    order.status = status
    await order.asave()
    return order


async def get_order_by_id(order_id: int) -> Order:
    return await Order.objects.prefetch_related("orderitem_set__product__images").aget(
        id=order_id
    )
