import logging

from aiogram.types import InputMediaPhoto, FSInputFile
from typing import Optional, List
from aiogram import Bot

from core.models import Product, ProductImage, BotSettings, News
from django.conf import settings


logger = logging.getLogger(__name__)


async def get_or_upload_product_image(bot: Bot, product_image: ProductImage) -> FSInputFile | str:
    if product_image.file_id:
        return product_image.file_id

    try:
        image_path = product_image.image.path
        file = FSInputFile(image_path)
        uploaded = await bot.send_photo(settings.TECHNICAL_CHAT_ID, file)
        file_id = uploaded.photo[-1].file_id
        product_image.file_id = file_id
        await product_image.asave()
        
        logger.info(f"Saved file_id for image {product_image.id}")
        return file_id
    except Exception as e:
        logger.error(f"Error uploading image {product_image.id}: {e}")
        return FSInputFile(product_image.image.path)


async def get_or_upload_news_image(bot: Bot, news: News) -> FSInputFile | str:
    if news.file_id:
        return news.file_id
    
    try:
        image_path = news.image.path
        file = FSInputFile(image_path)
        uploaded = await bot.send_photo(settings.TECHNICAL_CHAT_ID, file)
        file_id = uploaded.photo[-1].file_id
        news.file_id = file_id
        await news.asave()
        return file_id
    except Exception as e:
        logger.error(f"Error uploading news image {news.id}: {e}")
        return FSInputFile(news.image.path)


async def get_or_upload_template_image(bot: Bot) -> FSInputFile | str:
    bot_settings = await BotSettings.get_solo_async()

    if bot_settings.template_image_id:
        return bot_settings.template_image_id

    try:
        image_path = settings.TEMPLATE_IMAGE_PATH
        file = FSInputFile(image_path)
        uploaded = await bot.send_photo(settings.TECHNICAL_CHAT_ID, file)
        file_id = uploaded.photo[-1].file_id
        bot_settings.template_image_id = file_id
        await bot_settings.asave()
        return file_id
    except Exception as e:
        logger.error(f"Error uploading template image: {e}")
        return FSInputFile(settings.TEMPLATE_IMAGE_PATH)


async def get_main_image(bot: Bot, product: Product, caption: Optional[str] = None) -> InputMediaPhoto:
    try:
        image = await product.productimage_set.filter(is_main=True).aget()
        return InputMediaPhoto(media=await get_or_upload_product_image(bot, image), caption=caption)
    except ProductImage.DoesNotExist:
        try:
            image = await product.productimage_set.aget()
            return InputMediaPhoto(media=await get_or_upload_product_image(bot, image), caption=caption)
        except ProductImage.DoesNotExist:
            return InputMediaPhoto(media=await get_or_upload_template_image(bot), caption=caption)


async def build_media_group(bot: Bot, product_images: List[ProductImage], caption: Optional[str] = None) -> List[InputMediaPhoto]:
    media = []

    if not product_images:
        return media

    for image in product_images:
        if image.is_main:
            media.append(InputMediaPhoto(media=await get_or_upload_product_image(bot, image), caption=caption))
            break
    
    if not media:
        media.append(InputMediaPhoto(media=await get_or_upload_product_image(bot, product_images[0]), caption=caption))
    
    for image in product_images[1:]:
        media.append(InputMediaPhoto(media=await get_or_upload_product_image(bot, image)))
    
    return media