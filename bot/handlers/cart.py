from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command
from aiogram import Router, F

from core.models import TelegramUser, Product
from bot.data import text, keyboards, callback
from core.services import (
    get_product_by_id,
    get_cart,
    remove_from_cart,
    add_to_cart,
    clear_cart,
)


cart_router = Router(name="cart")


@cart_router.callback_query(callback.CartCallbackData.filter())
async def cart_callback(
    callback: CallbackQuery,
    callback_data: callback.CartCallbackData,
    user: TelegramUser,
) -> None:
    quantity = callback_data.quant
    product = None

    if callback_data.prod_id:
        try:
            product = await get_product_by_id(callback_data.prod_id)
        except Product.DoesNotExist:
            await callback.message.edit_text(
                text.PRODUCT_NOT_FOUND_TEXT,
                reply_markup=keyboards.TO_MAIN_MENU_KEYBOARD,
            )
            return

    if quantity == 0 and product:
        await remove_from_cart(user, product)
    elif quantity != None and product and quantity > 0:
        await add_to_cart(user, product, quantity)

    cart = await get_cart(user)
    content = text.get_cart_text(cart, callback_data.cart_offset)
    reply_markup = keyboards.get_cart_keyboard(
        cart,
        callback_data.prev_prod_id,
        callback_data.prev_cat_id,
        callback_data.cart_offset,
    )
    if callback.message.caption:
        await callback.message.delete()
        await callback.message.answer(content, reply_markup=reply_markup)
    else:
        await callback.message.edit_text(content, reply_markup=reply_markup)


@cart_router.callback_query(F.data == "clear_cart")
async def clear_cart_callback(callback: CallbackQuery, user: TelegramUser) -> None:
    await clear_cart(user)
    await callback.message.edit_text(
        text.get_cart_text([]),
        reply_markup=keyboards.get_cart_keyboard([]),
    )


@cart_router.message(Command("cart"))
async def cart_message(message: Message, user: TelegramUser):
    cart = await get_cart(user)
    await message.answer(
        text.get_cart_text(cart), reply_markup=keyboards.get_cart_keyboard(cart)
    )
