import asyncio
import redis.asyncio as redis

from aiogram import Bot
from logging import getLogger

from core.schemas import OrderUpdateSchema
from django.conf import settings
from bot.data import text
from bot.data.keyboards import get_order_keyboard


logger = getLogger(__name__)


async def listen_order_updates(bot: Bot):
    redis_client = None

    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            retry_on_timeout=True,
            health_check_interval=30
        )
        pubsub = redis_client.pubsub()
        await pubsub.subscribe("order_updates")
        logger.info("Listening for order updates...")

        while True:
            try:
                message = await asyncio.wait_for(
                    pubsub.get_message(ignore_subscribe_messages=True),
                    timeout=60.0
                )
                
                if not message or message["type"] != "message":
                    continue

                data = OrderUpdateSchema.model_validate_json(message["data"])
                try:
                    await bot.send_message(
                        chat_id=data.user_telegram_id,
                        text=text.get_order_status_updated_text(
                            order_id=data.order_id,
                            status=data.new_status,
                        ),
                        reply_markup=get_order_keyboard(data.order_id),
                    )
                except Exception as e:
                    logger.error(f"Failed to send notification: {e}")
                        
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                logger.info("Order updates listener shutting down...")
                break
            except redis.ConnectionError as e:
                logger.error(f"Redis connection lost: {e}. Reconnecting in 5s...")
                await asyncio.sleep(5)
                await pubsub.subscribe("order_updates")
                
    except Exception as e:
        logger.critical(f"Fatal error in listen_order_updates: {e}", exc_info=True)
        raise
    finally:
        if not redis_client: return

        try:
            await pubsub.unsubscribe("order_updates")
            await pubsub.close()
        except Exception as e:
            logger.warning(f"Error during pubsub cleanup: {e}")
        
        await redis_client.close()
        logger.info("Redis connection closed")