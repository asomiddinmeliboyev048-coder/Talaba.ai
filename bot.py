import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import settings
from handlers.generation import router as generation_router
from handlers.handwriting import router as handwriting_router
from handlers.menu import router as menu_router
from handlers.start import router as start_router


def create_bot() -> Bot:
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is not configured")
    return Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.include_router(start_router)
    dispatcher.include_router(generation_router)
    dispatcher.include_router(handwriting_router)
    dispatcher.include_router(menu_router)
    return dispatcher


async def run_polling() -> None:
    logging.info("Starting Talaba AI Telegram polling")
    bot = create_bot()
    dispatcher = create_dispatcher()
    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()
