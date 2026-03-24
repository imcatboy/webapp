from aiogram.filters import CommandStart, CommandObject
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command
from aiogram import Router, F

from core.models import TelegramUser, Product, Category, Cart
from bot.data import text, keyboards, callback
from core.services import (
    get_product_images_by_id,
    get_product_images_count,
    get_category_by_id,
    get_product_by_id,
    get_category_path,
    remove_from_cart,
    build_media_group,
    get_categories,
    get_main_image,
    get_cart_item,
    get_products,
    add_to_cart,
    has_cart,
)

products_router = Router(name="products")


@products_router.callback_query(callback.ProductCallbackData.filter())
async def product_callback(
    callback: CallbackQuery,
    callback_data: callback.ProductCallbackData,
    user: TelegramUser,
) -> None:
    try:
        product = await get_product_by_id(callback_data.prod_id)
    except Product.DoesNotExist:
        await callback.message.edit_text(
            text.PRODUCT_NOT_FOUND_TEXT, reply_markup=keyboards.TO_MAIN_MENU_KEYBOARD
        )
        return

    products = await get_products(
        category_id=product.category_id,
    )
    quantity = callback_data.quant
    category_path = await get_category_path(product.category)
    has_images = await get_product_images_count(product) > 1

    if quantity == 0:
        await remove_from_cart(user, product)
    elif quantity != None and quantity > 0:
        await add_to_cart(user, product, quantity)
    else:
        try:
            cart = await get_cart_item(user, product)
            quantity = cart.quantity
        except Cart.DoesNotExist:
            quantity = 0

    with_cart = await has_cart(user)
    image = await get_main_image(
        callback.bot,
        product,
        caption=text.get_product_text(product, category_path, quantity),
    )
    await callback.message.edit_media(
        media=image,
        reply_markup=keyboards.get_product_keyboard(
            product=product,
            products=products,
            current_category=product.category,
            quantity=quantity,
            has_cart=with_cart,
            has_images=has_images,
        ),
    )


@products_router.callback_query(callback.CatalogCallbackData.filter())
async def category_callback(
    callback: CallbackQuery,
    callback_data: callback.CatalogCallbackData,
    user: TelegramUser,
) -> None:
    parent_category = None
    current_category = None
    products = None
    categories = None
    category_path = None

    if callback_data.cat_id:
        try:
            current_category = await get_category_by_id(callback_data.cat_id)
        except Category.DoesNotExist:
            await callback.message.edit_text(
                text.CATEGORY_NOT_FOUND_TEXT,
                reply_markup=keyboards.TO_MAIN_MENU_KEYBOARD,
            )
            return

    if current_category:
        products = await get_products(
            category_id=current_category.id,
        )
        category_path = await get_category_path(current_category)
        categories = await get_categories(
            parent_category_id=current_category.id,
        )
    else:
        categories = await get_categories(
            level=0,
        )

    if current_category and current_category.parent_id:
        parent_category = await get_category_by_id(current_category.parent_id)

    with_cart = await has_cart(user)
    content = text.get_catalog_text(
        current_category,
        category_path,
        categories,
        products,
        callback_data.cats_offset,
        callback_data.prods_offset,
    )
    keyboard = keyboards.get_catalog_keyboard(
        callback_data.cats_offset,
        callback_data.prods_offset,
        parent_category,
        current_category,
        categories,
        products,
        with_cart,
    )
    if callback.message.caption:
        await callback.message.delete()
        await callback.message.answer(content, reply_markup=keyboard)
    else:
        await callback.message.edit_text(content, reply_markup=keyboard)


@products_router.callback_query(callback.ProductImagesCallbackData.filter())
async def product_images_callback(
    callback: CallbackQuery, callback_data: callback.ProductImagesCallbackData
) -> None:
    images = await get_product_images_by_id(callback_data.prod_id)
    media = await build_media_group(callback.bot, images)
    await callback.message.answer_media_group(media=media)
    await callback.message.send_copy(chat_id=callback.from_user.id)
    await callback.message.delete()


@products_router.message(
    CommandStart(deep_link=True, magic=F.args.regexp(r"product_(\d+)"))
)
async def product_message(
    message: Message, command: CommandObject, user: TelegramUser
) -> None:
    product_id = int(command.args.split("_")[1])

    try:
        product = await get_product_by_id(product_id)
    except Product.DoesNotExist:
        await message.edit_text(
            text.PRODUCT_NOT_FOUND_TEXT, reply_markup=keyboards.TO_MAIN_MENU_KEYBOARD
        )
        return

    category_path = await get_category_path(product.category)
    products = await get_products(
        category_id=product.category_id,
    )
    with_cart = await has_cart(user)
    await message.answer(
        text.get_product_text(product, category_path),
        reply_markup=keyboards.get_product_keyboard(
            product, products, product.category, has_cart=with_cart
        ),
    )


@products_router.message(Command("catalog"))
async def catalog_message(message: Message, user: TelegramUser):
    categories = await get_categories(level=0)
    with_cart = await has_cart(user)
    await message.answer(
        text.get_catalog_text(categories=categories),
        reply_markup=keyboards.get_catalog_keyboard(categories=categories, has_cart=with_cart),
    )