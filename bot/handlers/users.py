from aiogram.types import (
    Message,
    CallbackQuery,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
)
from aiogram.filters import CommandStart, Command
from aiogram import Router, F

from bot.data import text, keyboards
from core.services import get_faqs

users_router = Router(name="users")


@users_router.message(F.contact)
@users_router.message(CommandStart())
async def start_command(message: Message) -> None:
    await message.answer(
        text.WELCOME_TEXT.format(username=message.from_user.username),
        reply_markup=keyboards.MAIN_MENU_KEYBOARD,
    )


@users_router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery) -> None:
    content = text.WELCOME_TEXT.format(username=callback.from_user.username)

    if callback.message.caption:
        await callback.message.delete()
        await callback.message.answer(
            content,
            reply_markup=keyboards.MAIN_MENU_KEYBOARD,
        )
    else:
        await callback.message.edit_text(
            content,
            reply_markup=keyboards.MAIN_MENU_KEYBOARD,
        )


@users_router.inline_query()
async def faq_inline_query(inline_query: InlineQuery):
    query = inline_query.query.strip().lower()
    faqs = await get_faqs(query)

    results = []

    for faq in faqs:
        results.append(
            InlineQueryResultArticle(
                id=str(faq.id),
                title=faq.question,
                description=(
                    faq.answer[:100] + "..." if len(faq.answer) > 100 else faq.answer
                ),
                input_message_content=InputTextMessageContent(
                    message_text=f"<b>❓ {faq.question}</b>\n\n{faq.answer}",
                    parse_mode="HTML",
                ),
            )
        )

    if not query and len(results) > 5:
        results = results[:5]

    await inline_query.answer(results, cache_time=300, is_personal=True)


@users_router.message(Command("help"))
async def help_message(message: Message):
    await message.answer(text.HELP_TEXT, reply_markup=keyboards.MAIN_MENU_KEYBOARD)