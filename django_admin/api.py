from django.http import HttpRequest, HttpResponse
from typing import List, Optional
from ninja import Router

from core import schemas
from core.services import (
    get_products,
    get_categories,
    get_orders,
    get_order_by_id,
    create_order,
)
from core.services.cart import get_cart, add_to_cart, remove_from_cart, clear_cart
from core.services.products import (
    get_product_by_id,
    get_categories_tree,
    build_category_tree_nodes,
)


api_router = Router()


@api_router.get("/categories/tree", response=List[schemas.CategoryTreeNodeSchema])
async def get_categories_tree_api(
    request: HttpRequest,
) -> List[schemas.CategoryTreeNodeSchema]:
    categories = await get_categories_tree()
    return build_category_tree_nodes(categories)


@api_router.get("/categories", response=List[schemas.CategorySchema])
async def get_categories_api(
    request: HttpRequest,
    parent_category_id: Optional[int] = None,
    offset: Optional[int] = None,
    limit: Optional[int] = None,
) -> List[schemas.CategorySchema]:

    categories = await get_categories(
        parent_category_id=parent_category_id, offset=offset, limit=limit
    )
    return [schemas.CategorySchema.from_orm(category) for category in categories]


@api_router.get("/products", response=List[schemas.ProductSchema])
async def get_products_api(
    request: HttpRequest,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    offset: Optional[int] = None,
    limit: Optional[int] = None,
) -> List[schemas.ProductSchema]:
    products = await get_products(
        category_id=category_id, search=search, offset=offset, limit=limit
    )
    return [schemas.ProductSchema.from_orm(product) for product in products]


@api_router.get("/products/{product_id}", response=schemas.ProductSchema)
async def get_product_api(request: HttpRequest, product_id: int):
    product = await get_product_by_id(product_id)
    return schemas.ProductSchema.from_orm(product)


@api_router.get("/cart", response=schemas.CartSchema)
async def get_cart_api(request: HttpRequest):
    user = request.user
    cart = await get_cart(user)
    return schemas.CartSchema(
        items=[
            schemas.CartItemSchema(
                id=item.id,
                product=schemas.ProductSchema.from_orm(item.product),
                quantity=item.quantity,
                total=item.product.price * item.quantity,
            )
            for item in cart
        ],
        total=sum(item.product.price * item.quantity for item in cart),
    )


@api_router.post("/cart/add")
async def add_item_api(request, data: schemas.AddToCartSchema):
    user = request.user
    product = await get_product_by_id(data.product_id)
    await add_to_cart(user, product, data.quantity)
    return HttpResponse(status=204)


@api_router.delete("/cart/remove")
async def remove_item_api(request, data: schemas.RemoveFromCartSchema):
    user = request.user
    product = await get_product_by_id(data.product_id)
    await remove_from_cart(user, product)
    return HttpResponse(status=204)


@api_router.delete("/cart/clear")
async def clear_cart_api(request):
    user = request.user
    await clear_cart(user)
    return HttpResponse(status=204)


@api_router.get("/orders", response=List[schemas.OrderSchema])
async def get_orders_api(request: HttpRequest):
    user = request.user
    orders = await get_orders(user)
    return [
        schemas.OrderSchema(
            id=order.id,
            full_name=order.full_name,
            address=order.address,
            status=order.status,
            items=[
                schemas.OrderItemSchema(
                    id=item.id,
                    product=schemas.ProductSchema.from_orm(item.product),
                    quantity=item.quantity,
                    price=item.price,
                    total=item.price * item.quantity,
                )
                for item in order.orderitem_set.all()
            ],
            total=sum(item.price * item.quantity for item in order.orderitem_set.all()),
        )
        for order in orders
    ]


@api_router.get("/orders/{order_id}", response=schemas.OrderSchema)
async def get_order_api(request: HttpRequest, order_id: int):
    order = await get_order_by_id(order_id)
    return schemas.OrderSchema(
        id=order.id,
        full_name=order.full_name,
        address=order.address,
        status=order.status,
        items=[
            schemas.OrderItemSchema(
                id=item.id,
                product=schemas.ProductSchema.from_orm(item.product),
                quantity=item.quantity,
                price=item.price,
                total=item.price * item.quantity,
            )
            for item in order.orderitem_set.all()
        ],
        total=sum(item.price * item.quantity for item in order.orderitem_set.all()),
    )


@api_router.post("/orders/create", response=schemas.OrderSchema)
async def create_order_api(request: HttpRequest, data: schemas.CreateOrderSchema):
    user = request.user
    order = await create_order(user, data.full_name, data.address)
    return schemas.OrderSchema(
        id=order.id,
        full_name=order.full_name,
        address=order.address,
        status=order.status,
        items=[
            schemas.OrderItemSchema(
                id=item.id,
                product=schemas.ProductSchema.from_orm(item.product),
                quantity=item.quantity,
                price=item.price,
                total=item.price * item.quantity,
            )
            for item in order.orderitem_set.all()
        ],
        total=sum(item.price * item.quantity for item in order.orderitem_set.all()),
    )
