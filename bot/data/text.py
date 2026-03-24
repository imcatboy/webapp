from typing import List, Optional

from core.models.users import Cart, Order, OrderStatus
from core.models import Category, Product
from django.conf import settings


REQUIRED_CONTACT_TEXT = "<b>Добро пожаловать!</b> Для продолжения работы необходимо предоставить свой номер телефона"
WELCOME_TEXT = "<b>Добро пожаловать, {username}!</b> Если хочешь приобрести товары по низким ценам, то тебе к нам!"
REQUIRED_CONTACT_TEXT_ALERT = "<b>Для начала зарегистрируйтесь!</b>"
SUBSCRIPTION_REQUIRED_TEXT = (
    "<b>Для продолжения работы необходимо подписаться на каналы</b>"
)
SET_FULL_NAME_TEXT = "Введите ваше ФИО"
SET_FULL_NAME_ERROR_TEXT = "К сожалению, ваше ФИО не может быть пустым или превышать 255 символов. Введите ваше ФИО еще раз"
SET_ADDRESS_TEXT = "Введите ваш адрес доставки"
SET_ADDRESS_ERROR_TEXT = "К сожалению, ваш адрес доставки не может быть пустым или превышать 255 символов. Введите ваш адрес доставки еще раз"
CANCEL_STATE_TEXT = "Действие отменено"
NOT_ENOUGH_STOCK_TEXT = "Недостаточное количество товара <b>{product}</b>"
ORDER_CREATED_TEXT = "Заказ успешно создан!\n\n<a href='{payment_link}'>Ссылка на оплату</a>\n\nПосле оплаты заказа нажмите на кнопку <b>Я оплатил(а)</b>"
PAYMENT_COMPLETED_TEXT = "Заказ успешно оплачен! Спасибо за покупку!"
NOT_ACTUAL_ACTION_TEXT = "Это действие больше недоступно"
ORDER_ALREADY_CREATED_TEXT = "У вас уже есть неоплаченный заказ. Пожалуйста, оплатите или отмените его"
PRODUCT_NOT_FOUND_TEXT = "Товар не найден"
CATEGORY_NOT_FOUND_TEXT = "Категория не найдена"
ORDER_NOT_FOUND_TEXT = "Заказ не найден"
CANCEL_ORDER_TEXT = "Заказ успешно отменен"
NO_ACTIVE_ORDERS_TEXT = "Нет активных заказов"
HELP_TEXT = """💡 <b>Помощь</b>

Этот бот предназначен для покупки товаров по низким ценам. Для продолжения работы необходимо подписаться на каналы.

<b>/catalog</b> — Каталог товаров
<b>/cart</b> — Корзина
<b>/orders</b> — Мои заказы
<b>/help</b> — Помощь по командам"""
ORDER_STATUS_TEXT = {
    OrderStatus.PENDING: "Ожидание оплаты",
    OrderStatus.CONFIRMED: "Оплачен",
    OrderStatus.SHIPPED: "Отправлен",
    OrderStatus.DELIVERED: "Доставлен",
    OrderStatus.CANCELLED: "Отменен",
}

def get_catalog_text(
    current_category: Optional[Category] = None,
    category_path: Optional[List[Category]] = None,
    categories: Optional[List[Category]] = None,
    products: Optional[List[Product]] = None,
    categories_offset: int = 0,
    products_offset: int = 0,
) -> str:
    text = "<b>📚 Каталог</b>\n\n" if not current_category else f"<b>📌 {current_category.name}</b>\n\n"

    if category_path:
        text += f"<i>Каталог > {' > '.join([category.name for category in category_path])}</i>\n\n"

    if categories:
        text += (
            "<b>📌 Подкатегории</b>\n"
            if current_category
            else "<b>📌 Категории</b>\n"
        )
        maximum = min(categories_offset + settings.CATEGORIES_PER_PAGE, len(categories))

        for index, category in enumerate(categories[categories_offset:maximum]):
            text += f"{index + categories_offset + 1}. {category.name}\n"

        text += "\n"

    if products:
        text += f"<b>📦 Товары</b>\n"
        maximum = min(products_offset + settings.PRODUCTS_PER_PAGE, len(products))

        for index, product in enumerate(products[products_offset:maximum]):
            text += f"{index + products_offset + 1}. <b>{product.name}</b> — {product.price} ₽/шт.\n"

        text += "\n"
    
    if not categories and not products:
        text += "<i>📦 Категории и товары не найдены</i>\n"

    return text


def get_product_text(product: Product, category_path: Optional[List[Category]] = None, quantity: Optional[int] = None) -> str:
    text = f"<b>📦 {product.name}</b>\n\n"
    text += f"<i>Каталог > {' > '.join([category.name for category in category_path])} > {product.name}</i>\n\n"
    text += f"<b>{product.price} ₽/шт.</b>\n\n"
    text += f"<i>Доступно {product.count} шт.</i>\n\n"

    if quantity:
        text += f"<i>В корзине {quantity} шт. на сумму {quantity * product.price} ₽</i>\n"
    
    return text


def get_cart_text(cart: List[Cart], cart_offset: int = 0) -> str:
    text = "<b>🛒 Корзина</b>\n\n"
    price = 0
    
    for index, item in enumerate(cart):
        text += f"{index + cart_offset + 1}. {item.product.name} — {item.quantity} шт. <b>{item.quantity * item.product.price} ₽</b>\n"
        price += item.quantity * item.product.price
    
    if not cart:
        text += "<i>🛒 Корзина пуста</i>\n"
        return text

    text += f"\n<i>Итого:</i> <b>{price} ₽</b>"
    return text


def get_confirm_order_text(cart: List[Cart], full_name: str, address: str) -> str:
    text = "<b>💳 Создание заказа</b>\n\n"
    price = 0

    for index, item in enumerate(cart):
        text += f"{index + 1}. {item.product.name} — {item.quantity} шт. <b>{item.quantity * item.product.price} ₽</b>\n"
        price += item.quantity * item.product.price

    text += f"\n<b>ФИО:</b> {full_name}\n"
    text += f"<b>Адрес:</b> {address}\n"
    text += f"\n<b>Итого:</b> {price} ₽"
    return text


def get_orders_text(orders: List[Order], orders_offset: int = 0) -> str:
    text = "<b>📦 Мои заказы</b>\n\n"
    maximum = min(orders_offset + settings.ORDERS_PER_PAGE, len(orders))

    for index, order in enumerate(orders[orders_offset:maximum]):
        text += f"{index + orders_offset + 1}. <b>Заказ #{order.id}</b> — {order.created_at.strftime('%d.%m.%Y %H:%M')}\n"
        text += f"<b>ФИО:</b> {order.full_name}\n"
        text += f"<b>Адрес:</b> {order.address}\n"
        text += f"<b>Статус:</b> {ORDER_STATUS_TEXT[order.status]}\n"
        text += "\n"

        for item in order.orderitem_set.all():
            text += f"— <b>{item.product.name}</b> — {item.quantity} шт. {item.quantity * item.price} ₽\n"

        text += "\n"
    
    if not orders:
        text += "<i>📦 Заказы не найдены</i>\n"
    
    return text


def get_order_text(order: Order) -> str:
    text = f"<b>📦 Заказ #{order.id}</b>\n\n"
    text += f"<b>Дата создания:</b> {order.created_at.strftime('%d.%m.%Y %H:%M')}\n"
    text += f"<b>ФИО:</b> {order.full_name}\n"
    text += f"<b>Адрес:</b> {order.address}\n"
    text += f"<b>Статус:</b> {ORDER_STATUS_TEXT[order.status]}\n\n"
    price = 0

    for item in order.orderitem_set.all():
        price += item.quantity * item.price
        text += f"— <b>{item.product.name}</b> — {item.quantity} шт. {item.quantity * item.price} ₽\n"

    text += f"\n<b>Итого:</b> {price} ₽"
    return text


def get_order_status_updated_text(order_id: int, status: OrderStatus) -> str:
    return f"<b>{ORDER_STATUS_TEXT[status]}</b> — новый статус заказа #{order_id}"