from re import A
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    Chat,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Optional

from core.models.products import Product
from core.models import Category
from bot.data import callback
from django.conf import settings
from core.models.users import Cart, Order, OrderStatus


GET_CONTACT_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Оставить номер телефона", request_contact=True)]
    ],
    resize_keyboard=True,
    one_time_keyboard=True,
)


MAIN_MENU_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📚 Каталог", callback_data=callback.CatalogCallbackData().pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🛒 Корзина", callback_data=callback.CartCallbackData().pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="📦 Мои заказы", callback_data=callback.OrdersCallbackData().pack()
            )
        ],
    ]
)


TO_MAIN_MENU_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ]
)


TO_ORDERS_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📦 Мои заказы", callback_data=callback.OrdersCallbackData().pack()
            )
        ],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")],
    ]
)


TO_CART_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🛒 Корзина", callback_data=callback.CartCallbackData().pack()
            )
        ],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")],
    ]
)


CANCEL_STATE_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_state")]
    ]
)


ADMIN_DELETE_MESSAGE_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="❌ Удалить", callback_data="delete_message")]
    ]
)


CONFIRM_ORDER_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_order"),
            InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_order"),
        ]
    ]
)


PAYMENT_COMPLETED_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Я оплатил(а)", callback_data="payment_completed")]
    ]
)


def get_subscription_keyboard(groups: List[Chat]) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=group.title, url=group.invite_link)
                for group in groups
            ],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")],
        ]
    )
    return keyboard


def get_catalog_keyboard(
    categories_offset: int = 0,
    products_offset: int = 0,
    parent_category: Optional[Category] = None,
    current_category: Optional[Category] = None,
    categories: Optional[List[Category]] = None,
    products: Optional[List[Product]] = None,
    has_cart: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    row_extends: List[int] = []

    if parent_category:
        builder.add(
            InlineKeyboardButton(
                text="↩️ Назад",
                callback_data=callback.CatalogCallbackData(
                    cat_id=current_category.parent_id if current_category else None,
                ).pack(),
            )
        )
        row_extends.append(1)

    if not parent_category and current_category:
        builder.add(
            InlineKeyboardButton(
                text="↩️ Назад",
                callback_data=callback.CatalogCallbackData().pack(),
            )
        )
        row_extends.append(1)

    if categories:
        maximum = min(categories_offset + settings.CATEGORIES_PER_PAGE, len(categories))
        categories_count = maximum - categories_offset

        for index, category in enumerate(categories[categories_offset:maximum]):
            builder.add(
                InlineKeyboardButton(
                    text=f"{index + categories_offset + 1}. {category.name}",
                    callback_data=callback.CatalogCallbackData(
                        cat_id=category.id,
                    ).pack(),
                )
            )

        if categories_count // 5 > 0:
            row_extends.extend([5] * (categories_count // 5))
        if categories_count % 5 > 0:
            row_extends.append(categories_count % 5)

        arrow_count = 0

        if categories_offset > 0:
            builder.add(
                InlineKeyboardButton(
                    text="⬅️ Предыдущая",
                    callback_data=callback.CatalogCallbackData(
                        cat_id=current_category.id if current_category else None,
                        cats_offset=max(
                            0, categories_offset - settings.CATEGORIES_PER_PAGE
                        ),
                        prods_offset=products_offset,
                    ).pack(),
                )
            )
            arrow_count += 1

        if categories_offset + settings.CATEGORIES_PER_PAGE < len(categories):
            builder.add(
                InlineKeyboardButton(
                    text="➡️ Следующая",
                    callback_data=callback.CatalogCallbackData(
                        cat_id=current_category.id if current_category else None,
                        cats_offset=categories_offset + settings.CATEGORIES_PER_PAGE,
                        prods_offset=products_offset,
                    ).pack(),
                )
            )
            arrow_count += 1

        if arrow_count > 0:
            row_extends.append(arrow_count)

    if products:
        maximum = min(products_offset + settings.PRODUCTS_PER_PAGE, len(products))
        products_count = maximum - products_offset

        for index, product in enumerate(products[products_offset:maximum]):
            builder.add(
                InlineKeyboardButton(
                    text=f"{index + products_offset + 1}. {product.name}",
                    callback_data=callback.ProductCallbackData(
                        cat_id=current_category.id if current_category else None,
                        prod_id=product.id,
                    ).pack(),
                )
            )

        if products_count // 5 > 0:
            row_extends.extend([5] * (products_count // 5))
        if products_count % 5 > 0:
            row_extends.append(products_count % 5)

        arrow_count = 0

        if products_offset > 0:
            builder.add(
                InlineKeyboardButton(
                    text="⬅️ Предыдущяя",
                    callback_data=callback.CatalogCallbackData(
                        cat_id=current_category.id if current_category else None,
                        cats_offset=categories_offset,
                        prods_offset=max(
                            0, products_offset - settings.PRODUCTS_PER_PAGE
                        ),
                    ).pack(),
                )
            )
            arrow_count += 1

        if products_offset + settings.PRODUCTS_PER_PAGE < len(products):
            builder.add(
                InlineKeyboardButton(
                    text="➡️ Следующяя",
                    callback_data=callback.CatalogCallbackData(
                        cat_id=current_category.id if current_category else None,
                        cats_offset=categories_offset,
                        prods_offset=products_offset + settings.PRODUCTS_PER_PAGE,
                    ).pack(),
                )
            )
            arrow_count += 1

        if arrow_count > 0:
            row_extends.append(arrow_count)

    if has_cart:
        builder.add(
            InlineKeyboardButton(
                text="🛒 Корзина",
                callback_data=callback.CartCallbackData(
                    prev_cat_id=current_category.id if current_category else None,
                ).pack(),
            )
        )
        row_extends.append(2)

    builder.add(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    return builder.adjust(*row_extends).as_markup()


def get_product_keyboard(
    product: Product,
    products: List[Product],
    current_category: Optional[Category] = None,
    products_offset: int = 0,
    quantity: Optional[int] = None,
    has_cart: bool = False,
    has_images: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    row_extends: List[int] = [1]
    builder.add(
        InlineKeyboardButton(
            text="↩️ Назад",
            callback_data=callback.CatalogCallbackData(
                cat_id=current_category.id if current_category else None,
                prods_offset=products_offset,
            ).pack(),
        )
    )

    if not quantity:
        builder.add(
            InlineKeyboardButton(
                text="🛒 Добавить в корзину",
                callback_data=callback.ProductCallbackData(
                    prod_id=product.id,
                    quant=1,
                ).pack(),
            )
        )
        row_extends.append(1)
    else:
        builder.add(
            InlineKeyboardButton(
                text="➖ Убавить",
                callback_data=callback.ProductCallbackData(
                    prod_id=product.id,
                    quant=quantity - 1,
                ).pack(),
            ),
            InlineKeyboardButton(
                text="🗑️ Убрать",
                callback_data=callback.ProductCallbackData(
                    prod_id=product.id,
                    quant=0,
                ).pack(),
            ),
        )
        if quantity < product.count:
            builder.add(
                InlineKeyboardButton(
                    text="➕ Добавить",
                    callback_data=callback.ProductCallbackData(
                        prod_id=product.id,
                        quant=quantity + 1,
                    ).pack(),
                )
            )
            row_extends.append(3)
        else:
            row_extends.append(2)

    previous_product = None
    next_product = None

    if products:
        for index, product_item in enumerate(products):
            if product.id == product_item.id:
                previous_product = products[index - 1] if index - 1 >= 0 else None
                next_product = (
                    products[index + 1] if index + 1 < len(products) else None
                )
                break

    if previous_product:
        builder.add(
            InlineKeyboardButton(
                text="⬅️ Предыдущий",
                callback_data=callback.ProductCallbackData(
                    prod_id=previous_product.id,
                ).pack(),
            )
        )

    if next_product:
        builder.add(
            InlineKeyboardButton(
                text="➡️ Следующий",
                callback_data=callback.ProductCallbackData(
                    prod_id=next_product.id,
                ).pack(),
            )
        )

    if previous_product or next_product:
        row_extends.append((1 if previous_product else 0) + (1 if next_product else 0))

    if has_images:
        builder.add(
            InlineKeyboardButton(
                text="🖼️ Изображения",
                callback_data=callback.ProductImagesCallbackData(
                    prod_id=product.id
                ).pack(),
            )
        )
        row_extends.append(1)

    if has_cart:
        builder.add(
            InlineKeyboardButton(
                text="🛒 Корзина",
                callback_data=callback.CartCallbackData(
                    prev_prod_id=product.id,
                    prev_cat_id=current_category.id if current_category else None,
                ).pack(),
            )
        )
        row_extends.append(2)

    builder.add(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    return builder.adjust(*row_extends).as_markup()


def get_cart_keyboard(
    cart: List[Cart],
    prev_prod_id: Optional[int] = None,
    prev_cat_id: Optional[int] = None,
    cart_offset: int = 0,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    row_extends: List[int] = []

    if prev_prod_id and prev_cat_id:
        builder.add(
            InlineKeyboardButton(
                text="↩️ Назад",
                callback_data=callback.ProductCallbackData(
                    cat_id=prev_cat_id,
                    prod_id=prev_prod_id,
                ).pack(),
            )
        )
        row_extends.append(1)

    if prev_cat_id and not prev_prod_id:
        builder.add(
            InlineKeyboardButton(
                text="↩️ Назад",
                callback_data=callback.CatalogCallbackData(
                    cat_id=prev_cat_id,
                ).pack(),
            )
        )
        row_extends.append(1)

    for item in cart:
        builder.add(
            InlineKeyboardButton(
                text="➖ Убавить",
                callback_data=callback.CartCallbackData(
                    prev_prod_id=prev_prod_id,
                    prev_cat_id=prev_cat_id,
                    prod_id=item.product_id,
                    quant=item.quantity - 1,
                    cart_offset=cart_offset,
                ).pack(),
            ),
            InlineKeyboardButton(
                text=f"🗑️ {item.product.name}",
                callback_data=callback.CartCallbackData(
                    prev_prod_id=prev_prod_id,
                    prev_cat_id=prev_cat_id,
                    prod_id=item.product_id,
                    quant=0,
                    cart_offset=cart_offset,
                ).pack(),
            ),
            InlineKeyboardButton(
                text=f"🖼️ Открыть",
                callback_data=callback.ProductCallbackData(
                    cat_id=item.product.category_id,
                    prod_id=item.product_id,
                ).pack(),
            ),
        )

        if item.quantity < item.product.count:
            builder.add(
                InlineKeyboardButton(
                    text="➕ Добавить",
                    callback_data=callback.CartCallbackData(
                        prev_prod_id=prev_prod_id,
                        prev_cat_id=prev_cat_id,
                        prod_id=item.product_id,
                        quant=item.quantity + 1,
                        cart_offset=cart_offset,
                    ).pack(),
                )
            )
            row_extends.append(4)
        else:
            row_extends.append(3)

    arrow_count = 0

    if cart_offset > 0:
        builder.add(
            InlineKeyboardButton(
                text="⬅️ Предыдущая",
                callback_data=callback.CartCallbackData(
                    prev_prod_id=prev_prod_id,
                    prev_cat_id=prev_cat_id,
                    cart_offset=max(0, cart_offset - settings.CART_PER_PAGE),
                ).pack(),
            )
        )
        arrow_count += 1

    if cart_offset + settings.CART_PER_PAGE < len(cart):
        builder.add(
            InlineKeyboardButton(
                text="➡️ Следующая",
                callback_data=callback.CartCallbackData(
                    prev_prod_id=prev_prod_id,
                    prev_cat_id=prev_cat_id,
                    cart_offset=cart_offset + settings.CART_PER_PAGE,
                ).pack(),
            )
        )
        arrow_count += 1

    if arrow_count > 0:
        row_extends.append(arrow_count)

    if cart:
        builder.add(
            InlineKeyboardButton(text="🛒 Очистить корзину", callback_data="clear_cart")
        )
        builder.add(
            InlineKeyboardButton(text="💳 Создать заказ", callback_data="create_order")
        )
        row_extends.append(2)

    builder.add(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    row_extends.append(1)
    return builder.adjust(*row_extends).as_markup()


def get_orders_keyboard(
    orders: List[Order], orders_offset: int = 0
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    row_extends: List[int] = []

    maximum = min(orders_offset + settings.ORDERS_PER_PAGE, len(orders))
    orders_count = maximum - orders_offset

    for index, order in enumerate(orders[orders_offset:maximum]):
        builder.add(
            InlineKeyboardButton(
                text=f"{index + orders_offset + 1}. Заказ #{order.id}",
                callback_data=callback.OrderCallbackData(order_id=order.id).pack(),
            )
        )

    if orders_count // 5 > 0:
        row_extends.extend([5] * (orders_count // 5))
    if orders_count % 5 > 0:
        row_extends.append(orders_count % 5)

    arrow_count = 0

    if orders_offset > 0:
        builder.add(
            InlineKeyboardButton(
                text="⬅️ Предыдущая",
                callback_data=callback.OrdersCallbackData(
                    orders_offset=max(0, orders_offset - settings.ORDERS_PER_PAGE)
                ).pack(),
            )
        )
        arrow_count += 1

    if orders_offset + settings.ORDERS_PER_PAGE < len(orders):
        builder.add(
            InlineKeyboardButton(
                text="➡️ Следующая",
                callback_data=callback.OrdersCallbackData(
                    orders_offset=orders_offset + settings.ORDERS_PER_PAGE
                ).pack(),
            )
        )
        arrow_count += 1

    if arrow_count > 0:
        row_extends.append(arrow_count)

    builder.add(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    row_extends.append(1)
    return builder.adjust(*row_extends).as_markup()


def get_order_keyboard(order_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text="↩️ К заказу",
            callback_data=callback.OrderCallbackData(order_id=order_id).pack(),
        )
    )
    builder.add(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    return builder.as_markup()


def get_order_status_keyboard(
    order_id: int, current_status: OrderStatus
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if current_status != OrderStatus.CONFIRMED:
        builder.add(
            InlineKeyboardButton(
                text="✅ Оплачен",
                callback_data=callback.OrderStatusCallbackData(
                    order_id=order_id, status=OrderStatus.CONFIRMED
                ).pack(),
            ),
        )
    if current_status != OrderStatus.SHIPPED:
        builder.add(
            InlineKeyboardButton(
                text="🚚 Доставляется",
                callback_data=callback.OrderStatusCallbackData(
                    order_id=order_id, status=OrderStatus.SHIPPED
                ).pack(),
            ),
        )
    if current_status != OrderStatus.DELIVERED:
        builder.add(
            InlineKeyboardButton(
                text="📦 Доставлен",
                callback_data=callback.OrderStatusCallbackData(
                    order_id=order_id, status=OrderStatus.DELIVERED
                ).pack(),
            ),
        )
    if current_status != OrderStatus.CANCELLED:
        builder.add(
            InlineKeyboardButton(
                text="❌ Отменен",
                callback_data=callback.OrderStatusCallbackData(
                    order_id=order_id, status=OrderStatus.CANCELLED
                ).pack(),
            ),
        )
    return builder.adjust(3).as_markup()
