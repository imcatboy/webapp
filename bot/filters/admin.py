from aiogram.filters import BaseFilter
from aiogram.types import Message

from core.models import BotSettings


class IsAdmin(BaseFilter):
    
    async def get_admin_chat_id(self) -> int:
        bot_settings = await BotSettings.get_solo_async()
        return bot_settings.admin_chat_id

    async def __call__(self, message: Message) -> bool:
        return message.chat.id == await self.get_admin_chat_id()
