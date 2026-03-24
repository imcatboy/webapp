from aiogram.filters.callback_data import CallbackData
from typing import Optional

from core.models.users import OrderStatus


class CatalogCallbackData(CallbackData, prefix="catalog"):
    cat_id: Optional[int] = None
    cats_offset: int = 0
    prods_offset: int = 0


class ProductCallbackData(CallbackData, prefix="product"):
    prod_id: int
    quant: Optional[int] = None


class CartCallbackData(CallbackData, prefix="cart"):
    prev_prod_id: Optional[int] = None
    prev_cat_id: Optional[int] = None
    prod_id: Optional[int] = None
    quant: Optional[int] = None
    cart_offset: int = 0


class ProductImagesCallbackData(CallbackData, prefix="product_images"):
    prod_id: int


class OrdersCallbackData(CallbackData, prefix="orders"):
    orders_offset: int = 0


class OrderCallbackData(CallbackData, prefix="order"):
    order_id: int


class OrderStatusCallbackData(CallbackData, prefix="order_status"):
    order_id: int
    status: OrderStatus