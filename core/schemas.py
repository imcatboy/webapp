from __future__ import annotations

from typing import List, Optional, Annotated
from ninja import Schema, Field

from core.models.users import OrderStatus


NoZeroInt = Annotated[int, Field(ge=0)]


class OrderUpdateSchema(Schema):
    order_id: int
    user_telegram_id: int
    new_status: OrderStatus


class NewsBroadcastSchema(Schema):
    news_id: int


class ProductImageSchema(Schema):
    id: int
    image: str


class CategorySchema(Schema):
    id: int
    name: str
    parent: Optional[CategorySchema] = None


class ProductSchema(Schema):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    count: int
    images: List[ProductImageSchema]


class CategoryTreeNodeSchema(Schema):
    id: int
    name: str
    level: int
    children: List[CategoryTreeNodeSchema] = []


class CartItemSchema(Schema):
    id: int
    product: ProductSchema
    quantity: int
    total: float


class CartSchema(Schema):
    items: List[CartItemSchema]
    total: float


class OrderItemSchema(Schema):
    id: int
    product: ProductSchema
    quantity: int
    price: float
    total: float


class OrderSchema(Schema):
    id: int
    full_name: str
    address: str
    status: OrderStatus
    items: List[OrderItemSchema]
    total: float


class AddToCartSchema(Schema):
    product_id: int
    quantity: NoZeroInt


class RemoveFromCartSchema(Schema):
    product_id: int


class CreateOrderSchema(Schema):
    full_name: str
    address: str