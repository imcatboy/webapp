import logging

from typing import Any, Callable, Dict, Union, List
from aiogram.enums import ChatMemberStatus
from aiogram import BaseMiddleware, Bot
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineQuery,
    Chat,
)

from bot.data import text, keyboards
from core.models import BotSettings

logger = logging.getLogger(__name__)


class SubscriptionMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable,
        event: Union[Message, CallbackQuery, InlineQuery],
        data: Dict[str, Any],
    ) -> Any:
        bot: Bot = data["bot"]
        settings = await BotSettings.get_solo_async()
        required_groups: List[Chat] = []

        for group_id in settings.required_group_ids:
            try:
                group = await bot.get_chat(group_id)
                member = await bot.get_chat_member(group_id, event.from_user.id)

                if member.status not in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
                    required_groups.append(group)
            except Exception as e:
                logger.error(f"Error getting chat {group_id}: {e}")
                continue
        
        if required_groups:
            keyboard = keyboards.get_subscription_keyboard(required_groups)
            await event.answer(text.SUBSCRIPTION_REQUIRED_TEXT, reply_markup=keyboard)
            return None

        return await handler(event, data)