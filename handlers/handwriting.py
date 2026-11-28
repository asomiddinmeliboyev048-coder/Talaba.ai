from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from services.handwriting_service import build_handwriting_pdf

router = Router(name="handwriting")


class HandwritingStates(StatesGroup):
    text = State()
    style = State()
    paper = State()
    ink = State()


def _keyboard(prefix: str, options: list[tuple[str, str]]):
    builder = InlineKeyboardBuilder()
    for label, value in options:
        builder.add(InlineKeyboardButton(text=label, callback_data=f"hand:{prefix}:{value}"))
    builder.adjust(2)
    return builder.as_markup()


async def begin_handwriting(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(HandwritingStates.text)
    await message.answer(
        "✍️ <b>Qo'lda yozuv generatori</b>\n\n"
        "Qo'lyozma ko'rinishiga o'tkazish uchun matningizni yuboring. "
        "6000 belgigacha qabul qilinadi."
    )


@router.message(HandwritingStates.text)
async def receive_handwriting_text(message: Message, state: FSMContext) -> None:
    content = (message.text or "").strip()
    if not content:
        await message.answer("Iltimos, matn yuboring.")
        return
    if len(content) > 6000:
        await message.answer("Matn 6000 belgidan oshmasin. Uni qismlarga bo'lib yuboring.")
        return
    await state.update_data(handwriting_text=content)
    await state.set_state(HandwritingStates.style)
    await message.answer(
        "Yozuv ko'rinishini tanlang:",
        reply_markup=_keyboard("style", [
            ("✍️ Oddiy", "normal"),
            ("🖋 Realistik", "realistic"),
        ]),
    )


@router.callback_query(HandwritingStates.style, F.data.startswith("hand:style:"))
async def choose_style(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    if value not in {"normal", "realistic"}:
        await callback.answer("Tanlov noto'g'ri", show_alert=True)
        return
    await state.update_data(handwriting_style=value)
    await state.set_state(HandwritingStates.paper)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Qog'oz turini tanlang:",
            reply_markup=_keyboard("paper", [
                ("📄 Oq qog'oz", "plain"),
                ("📒 Chiziqli", "lined"),
                ("▦ Katakli", "grid"),
            ]),
        )


@router.callback_query(HandwritingStates.paper, F.data.startswith("hand:paper:"))
async def choose_paper(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    if value not in {"plain", "lined", "grid"}:
        await callback.answer("Tanlov noto'g'ri", show_alert=True)
        return
    await state.update_data(handwriting_paper=value)
    await state.set_state(HandwritingStates.ink)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Ruchka rangini tanlang:",
            reply_markup=_keyboard("ink", [
                ("🔵 Ko'k", "blue"),
                ("⚫ Qora", "black"),
            ]),
        )


@router.callback_query(HandwritingStates.ink, F.data.startswith("hand:ink:"))
async def finish_handwriting(callback: CallbackQuery, state: FSMContext) -> None:
    ink = (callback.data or "").rsplit(":", 1)[-1]
    if ink not in {"blue", "black"}:
        await callback.answer("Rang tanlovi noto'g'ri", show_alert=True)
        return
    data = await state.get_data()
    await state.clear()
    await callback.answer("PDF tayyorlanmoqda")
    if not callback.message:
        return
    status = await callback.message.answer("⏳ Qo'lyozma PDF tayyorlanmoqda...")
    try:
        pdf = build_handwriting_pdf(
            text=data["handwriting_text"],
            style=data["handwriting_style"],
            paper=data["handwriting_paper"],
            ink=ink,
        )
        await callback.message.answer_document(
            BufferedInputFile(pdf, filename="talaba_ai_qolyozma.pdf"),
            caption=(
                "✍️ Qo'lyozma PDF tayyor. "
                "Realistik rejim vizual simulyatsiya bo'lib, haqiqiy inson yozuvi yoki "
                "muayyan shaxsning imzosini takrorlamaydi."
            ),
        )
        await status.edit_text("✅ Tayyor!")
    except Exception:
        await status.edit_text("⚠️ PDF yaratishda xatolik yuz berdi. Qayta urinib ko'ring.")
        raise
