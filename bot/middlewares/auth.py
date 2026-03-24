import datetime
import logging
import json

from typing import Any, Callable, Dict, Union
from aiogram import BaseMiddleware
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineQuery,
)

from core.models import TelegramUser
from core.services import create_user, get_user, update_user
from bot.data import text, keyboards

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable,
        event: Union[Message, CallbackQuery, InlineQuery],
        data: Dict[str, Any],
    ) -> Any:
        telegram_user = None

        if hasattr(event, "from_user") and event.from_user:
            telegram_user = event.from_user

        if not telegram_user:
            return await handler(event, data)

        try:
            user = await get_user(telegram_user.id)

            if telegram_user.username and user.username != telegram_user.username:
                user = await update_user(user, telegram_user.username)

            data["user"] = user
            log_data = {
                'timestamp': datetime.datetime.now(datetime.UTC).isoformat(),
                'telegram_id': telegram_user.id,
                'event_type': event.__class__.__name__,
            }
            
            logger.info(f"UPDATE: {json.dumps(log_data)}")
            return await handler(event, data)
        except TelegramUser.DoesNotExist:
            pass

        if isinstance(event, Message) and event.contact:
            user = await create_user(
                telegram_id=telegram_user.id,
                phone_number=event.contact.phone_number,
                username=telegram_user.username or telegram_user.first_name,
            )
            data["user"] = user
            logger.info(f"User {user.username} created")
            return await handler(event, data)

        if isinstance(event, Message):
            await event.reply(text.REQUIRED_CONTACT_TEXT, reply_markup=keyboards.GET_CONTACT_KEYBOARD)
        elif isinstance(event, CallbackQuery):
            await event.answer(text.REQUIRED_CONTACT_TEXT_ALERT, show_alert=True)
            await event.message.reply(text.REQUIRED_CONTACT_TEXT, reply_markup=keyboards.GET_CONTACT_KEYBOARD)