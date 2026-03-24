from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram import Router, F

from core.services import (
    get_order_by_status,
    get_cart,
    create_order,
    update_order_status,
    get_orders,
    get_order_by_id,
)
from core.models.users import OrderStatus, TelegramUser
from bot.actions.orders import send_order_to_admin_chat
from core.exceptions import NotEnoughStockError
from bot.data import text, keyboards, callback
from bot.data.state import CreateOrderState
from core.models import Order


orders_router = Router(name="orders")


@orders_router.callback_query(F.data == "create_order")
async def create_order_message(
    callback: CallbackQuery, state: FSMContext, user: TelegramUser
) -> None:
    try:
        await get_order_by_status(user, OrderStatus.PENDING)
        await callback.message.answer(
            text.ORDER_ALREADY_CREATED_TEXT, reply_markup=keyboards.TO_CART_KEYBOARD
        )
    except Order.DoesNotExist:
        pass

    await state.set_state(CreateOrderState.full_name)
    await callback.message.answer(
        text.SET_FULL_NAME_TEXT, reply_markup=keyboards.CANCEL_STATE_KEYBOARD
    )


@orders_router.message(CreateOrderState.full_name)
async def set_full_name_message(message: Message, state: FSMContext) -> None:
    if not message.text or len(message.text) > 255:
        await message.answer(
            text.SET_FULL_NAME_ERROR_TEXT, reply_markup=keyboards.CANCEL_STATE_KEYBOARD
        )
        return

    await state.update_data(full_name=message.text)
    await state.set_state(CreateOrderState.address)
    await message.answer(
        text.SET_ADDRESS_TEXT, reply_markup=keyboards.CANCEL_STATE_KEYBOARD
    )


@orders_router.message(CreateOrderState.address)
async def set_address_message(
    message: Message, state: FSMContext, user: TelegramUser
) -> None:
    if not message.text or len(message.text) > 255:
        await message.answer(
            text.SET_ADDRESS_ERROR_TEXT, reply_markup=keyboards.CANCEL_STATE_KEYBOARD
        )
        return

    await state.update_data(address=message.text)
    data = await state.get_data()
    cart = await get_cart(user)
    content = text.get_confirm_order_text(cart, data["full_name"], data["address"])
    await message.answer(content, reply_markup=keyboards.CONFIRM_ORDER_KEYBOARD)


@orders_router.callback_query(F.data == "confirm_order")
async def confirm_order_callback(
    callback: CallbackQuery, state: FSMContext, user: TelegramUser
) -> None:
    if not await state.get_state():
        await callback.message.answer(
            text.NOT_ACTUAL_ACTION_TEXT, reply_markup=keyboards.TO_CART_KEYBOARD
        )
        return

    data = await state.get_data()
    try:
        await create_order(user, data["full_name"], data["address"])
    except NotEnoughStockError as e:
        await callback.message.answer(
            text.NOT_ENOUGH_STOCK_TEXT.format(product=e.product.name),
            reply_markup=keyboards.TO_CART_KEYBOARD,
        )
        return
    await state.clear()
    await callback.message.answer(
        text.ORDER_CREATED_TEXT.format(payment_link="ССЫЛКА НА ОПЛАТУ"),
        reply_markup=keyboards.PAYMENT_COMPLETED_KEYBOARD,
    )


@orders_router.callback_query(F.data == "payment_completed")
async def payment_completed_callback(
    callback: CallbackQuery, user: TelegramUser
) -> None:
    try:
        order = await get_order_by_status(user, OrderStatus.PENDING)
    except Order.DoesNotExist:
        await callback.message.edit_text(
            text.ORDER_NOT_FOUND_TEXT, reply_markup=keyboards.TO_ORDERS_KEYBOARD
        )
        return

    await update_order_status(order, OrderStatus.CONFIRMED)
    await callback.message.edit_text(
        text.PAYMENT_COMPLETED_TEXT, reply_markup=keyboards.TO_ORDERS_KEYBOARD
    )
    await send_order_to_admin_chat(callback.bot, order)


@orders_router.callback_query(F.data == "cancel_state")
async def cancel_state_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.answer(
        text.CANCEL_STATE_TEXT, reply_markup=keyboards.TO_MAIN_MENU_KEYBOARD
    )


@orders_router.callback_query(F.data == "cancel_order")
async def cancel_order_callback(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        text.CANCEL_ORDER_TEXT, reply_markup=keyboards.TO_CART_KEYBOARD
    )


@orders_router.callback_query(callback.OrdersCallbackData.filter())
async def orders_callback(
    callback: CallbackQuery,
    callback_data: callback.OrdersCallbackData,
    user: TelegramUser,
) -> None:
    orders = await get_orders(user)
    content = text.get_orders_text(orders, callback_data.orders_offset)
    reply_markup = keyboards.get_orders_keyboard(orders, callback_data.orders_offset)

    if callback.message.caption:
        await callback.message.delete()
        await callback.message.answer(content, reply_markup=reply_markup)
    else:
        await callback.message.edit_text(content, reply_markup=reply_markup)


@orders_router.callback_query(callback.OrderCallbackData.filter())
async def order_callback(
    callback: CallbackQuery,
    callback_data: callback.OrderCallbackData,
) -> None:
    try:
        order = await get_order_by_id(callback_data.order_id)
    except Order.DoesNotExist:
        await callback.message.edit_text(
            text.ORDER_NOT_FOUND_TEXT, reply_markup=keyboards.TO_ORDERS_KEYBOARD
        )
        return

    content = text.get_order_text(order)
    await callback.message.edit_text(content, reply_markup=keyboards.TO_ORDERS_KEYBOARD)


@orders_router.message(Command("orders"))
async def orders_message(message: Message, user: TelegramUser):
    orders = await get_orders(user)
    await message.answer(
        text.get_orders_text(orders),
        reply_markup=keyboards.get_orders_keyboard(orders),
    )
