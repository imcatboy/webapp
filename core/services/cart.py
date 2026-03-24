from typing import List, Optional

from core.models import Cart, Product, TelegramUser
from core.exceptions import NotEnoughStockError


async def get_cart(
    user: TelegramUser, offset: Optional[int] = None, limit: Optional[int] = None
) -> List[Cart]:
    query = Cart.objects.prefetch_related("product__images").filter(user=user)

    if offset and limit:
        query = query[offset:offset+limit]

    return [cart async for cart in query]


async def get_cart_item(user: TelegramUser, product: Product) -> Cart:
    return await Cart.objects.aget(user=user, product=product)


async def add_to_cart(user: TelegramUser, product: Product, quantity: int) -> Cart:
    if quantity > product.count:
        raise NotEnoughStockError(product, quantity)

    cart, _ = await Cart.objects.aget_or_create(user=user, product=product)
    cart.quantity = quantity
    await cart.asave()
    return cart


async def remove_from_cart(user: TelegramUser, product: Product) -> None:
    await Cart.objects.filter(user=user, product=product).adelete()


async def clear_cart(user: TelegramUser) -> None:
    await Cart.objects.filter(user=user).adelete()


async def has_cart(user: TelegramUser) -> bool:
    return await Cart.objects.filter(user=user).aexists()