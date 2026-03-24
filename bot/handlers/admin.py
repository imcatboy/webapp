from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command
from aiogram import Router, F

from core.services import get_order_by_id, update_order_status, get_active_orders
from bot.data import callback, text, keyboards
from bot.filters import IsAdmin
from core.models import Order

admin_router = Router(name="admin")
admin_router.message.filter(IsAdmin())


@admin_router.callback_query(callback.OrderStatusCallbackData.filter())
async def order_status_callback(callback: CallbackQuery, callback_data: callback.OrderStatusCallbackData):
    try:
        order = await get_order_by_id(callback_data.order_id)
    except Order.DoesNotExist:
        await callback.message.edit_text(
            text.ORDER_NOT_FOUND_TEXT, reply_markup=keyboards.ADMIN_DELETE_MESSAGE_KEYBOARD
        )
        return

    await update_order_status(order, callback_data.status)
    await callback.message.edit_text(
        text.get_order_text(order),
        reply_markup=keyboards.get_order_status_keyboard(order_id=order.id, current_status=order.status)
    )


@admin_router.message(Command("active_orders"))
async def active_orders_message(message: Message):
    orders = await get_active_orders()

    for order in orders:
        await message.answer(
            text.get_order_text(order),
            reply_markup=keyboards.get_order_status_keyboard(order_id=order.id, current_status=order.status)
        )
    
    if not orders:
        await message.answer(
            text.NO_ACTIVE_ORDERS_TEXT,
            reply_markup=keyboards.ADMIN_DELETE_MESSAGE_KEYBOARD
        )


@admin_router.callback_query(F.data == "delete_message")
async def delete_message_callback(callback: CallbackQuery):
    await callback.message.delete()