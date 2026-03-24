import asyncio
import redis.asyncio as redis

from aiogram import Bot
from logging import getLogger

from core.services import get_news_by_id, get_users, get_or_upload_news_image, update_news
from core.schemas import NewsBroadcastSchema
from django.conf import settings


logger = getLogger(__name__)


async def listen_news_broadcast(bot: Bot):
    redis_client = None

    try:
        redis_client = redis.from_url(
            settings.REDIS_URL, retry_on_timeout=True, health_check_interval=30
        )
        pubsub = redis_client.pubsub()
        await pubsub.subscribe("news_broadcast")
        logger.info("Listening for news broadcast...")

        while True:
            try:
                message = await asyncio.wait_for(
                    pubsub.get_message(ignore_subscribe_messages=True), timeout=60.0
                )

                if not message or message["type"] != "message":
                    continue

                data = NewsBroadcastSchema.model_validate_json(message["data"])
                news = await get_news_by_id(data.news_id)
                users = await get_users()
                image = None
                sent_count = 0
                error_count = 0

                if news.image:
                    image = await get_or_upload_news_image(bot, news)

                for user in users:
                    try:
                        if image:
                            await bot.send_photo(
                                user.telegram_id, image, caption=news.text
                            )
                        else:
                            await bot.send_message(user.telegram_id, news.text)
                        
                        sent_count += 1
                    except Exception as e:
                        logger.error(
                            f"Error sending news to user {user.telegram_id}: {e}"
                        )
                        error_count += 1

                await update_news(news, sent_count, error_count)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                logger.info("News broadcast listener shutting down...")
                break
            except redis.ConnectionError as e:
                logger.error(f"Redis connection lost: {e}. Reconnecting in 5s...")
                await asyncio.sleep(5)
                await pubsub.subscribe("news_broadcast")

    except Exception as e:
        logger.critical(f"Fatal error in listen_news_broadcast: {e}", exc_info=True)
        raise
    finally:
        if not redis_client:
            return

        try:
            await pubsub.unsubscribe("news_broadcast")
            await pubsub.close()
        except Exception as e:
            logger.warning(f"Error during pubsub cleanup: {e}")

        await redis_client.close()
        logger.info("Redis connection closed")
