import asyncio
import logging
import os
import sys
import django

from aiogram.client.default import DefaultBotProperties
from logging.handlers import RotatingFileHandler
from aiogram import Bot, Dispatcher, Router
from aiogram.types import BotCommand
from aiogram.enums import ParseMode
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()


from bot.listeners import listen_order_updates, listen_news_broadcast
from bot.middlewares import AuthMiddleware, SubscriptionMiddleware
from bot.handlers import user_routers, admin_routers
from django.conf import settings


def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = RotatingFileHandler(
        log_dir / "bot.log", maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logging.getLogger("aiogram.event").setLevel(logging.INFO)
    logging.getLogger("aiogram.dispatcher").setLevel(logging.INFO)


setup_logging()
logger = logging.getLogger(__name__)
bot = Bot(
    settings.TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dispatcher = Dispatcher()


async def start_bot():
    user_commands = [
        BotCommand(command="start", description="Начать работу с ботом"),
        BotCommand(command="help", description="Помощь по командам"),
        BotCommand(command="catalog", description="Каталог товаров"),
        BotCommand(command="cart", description="Корзина"),
        BotCommand(command="orders", description="Мои заказы"),
    ]
    await bot.set_my_commands(user_commands)
    user_router = Router()
    user_router.include_routers(*user_routers)
    user_router.message.middleware(AuthMiddleware())
    user_router.callback_query.middleware(AuthMiddleware())
    user_router.inline_query.middleware(AuthMiddleware())
    user_router.message.middleware(SubscriptionMiddleware())
    user_router.callback_query.middleware(SubscriptionMiddleware())
    user_router.inline_query.middleware(SubscriptionMiddleware())
    dispatcher.include_router(user_router)
    dispatcher.include_routers(*admin_routers)
    listen_order_task = asyncio.create_task(listen_order_updates(bot))
    listen_news_task = asyncio.create_task(listen_news_broadcast(bot))
    logger.info("Bot is starting...")

    try:
        await dispatcher.start_polling(bot)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user")
    finally:
        listen_order_task.cancel()
        listen_news_task.cancel()
        await bot.session.close()
        logger.info("Bot session closed")


if __name__ == "__main__":
    asyncio.run(start_bot())
