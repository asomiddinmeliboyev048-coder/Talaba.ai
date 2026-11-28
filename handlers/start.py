from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from keyboards.main_menu import main_menu_keyboard

router = Router(name="start")


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    first_name = message.from_user.first_name if message.from_user else "talaba"
    await message.answer(
        f"Assalomu alaykum, {first_name}! 🎓\n\n"
        "Men <b>Talaba AI</b> — o'quv topshiriqlarini tayyorlash, "
        "tushunish va hujjatlashtirishda yordam beruvchi akademik yordamchiman.\n\n"
        "Boshlash uchun kerakli xizmatni tanlang:",
        reply_markup=main_menu_keyboard(),
    )
