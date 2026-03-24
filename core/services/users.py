from typing import List

from core.models import TelegramUser


async def create_user(
    telegram_id: int, phone_number: str, username: str
) -> TelegramUser:
    try:
        existing_user = await TelegramUser.objects.aget(telegram_id=telegram_id)
        return existing_user
    except TelegramUser.DoesNotExist:
        user = TelegramUser(
            telegram_id=telegram_id, phone_number=phone_number, username=username
        )
        await user.asave()
        return user


async def get_user(telegram_id: int) -> TelegramUser:
    return await TelegramUser.objects.aget(telegram_id=telegram_id)


async def update_user(user: TelegramUser, username: str) -> TelegramUser:
    user.username = username
    await user.asave()
    return user


async def get_users() -> List[TelegramUser]:
    return [user async for user in TelegramUser.objects.all()]
