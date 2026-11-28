from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    items = [
        ("📝 Referat", "service:referat"),
        ("📚 Mustaqil ish", "service:independent_work"),
        ("✍️ Qo'lda yozuv", "service:handwriting"),
        ("📄 PDF / Word", "service:documents"),
        ("📊 Prezentatsiya", "service:presentation"),
        ("📖 Konspekt", "service:summary"),
        ("🧩 Test generatori", "service:quiz"),
        ("👑 Premium", "premium:open"),
    ]
    for label, callback_data in items:
        builder.button(text=label, callback_data=callback_data)
    builder.adjust(2)
    return builder.as_markup()
