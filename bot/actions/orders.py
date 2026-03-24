import logging

from aiogram import Bot

from core.models import Order, BotSettings
from bot.data import text, keyboards


logger = logging.getLogger(__name__)


async def send_order_to_admin_chat(bot: Bot, order: Order):
    try:
        settings = await BotSettings.get_solo_async()
        content = text.get_order_text(order=order)
        keyboard = keyboards.get_order_status_keyboard(order_id=order.id)
        await bot.send_message(
            chat_id=settings.admin_chat_id,
            text=content,
            reply_markup=keyboard
        )
        logger.info(f"Order {order.id} sent to admin chat")
    except Exception as e:
        logger.error(f"Error sending order {order.id} to admin chat: {e}")