import logging
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from services.handwriting_ai import HandwritingAIService

router = Router(name="handwriting")
logger = logging.getLogger(__name__)


class HandwritingStates(StatesGroup):
    sample = State()
    work_type = State()
    subject = State()
    topic = State()
    instructions = State()
    pages = State()
    language = State()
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
    await state.set_state(HandwritingStates.sample)
    await message.answer(
        "✍️ <b>AI qo‘lyozma generatori</b>\n\n"
        "Avval o‘zingizga yoqqan qo‘l yozuvi namunasini yuboring. "
        "Rasmni oddiy foto yoki rasm fayli (JPG/PNG) sifatida yuborishingiz mumkin.\n\n"
        "Namuna yozuv uslubini — qiyalik, harflar shakli va oraliqlarni — tushunish uchun ishlatiladi."
    )


@router.message(HandwritingStates.sample, F.photo)
async def receive_sample_photo(message: Message, state: FSMContext) -> None:
    photo = message.photo[-1]
    buffer = await message.bot.download(photo)
    if not buffer:
        await message.answer("Rasmni yuklab bo‘lmadi. Iltimos, qayta yuboring.")
        return
    image_bytes = buffer.getvalue()
    if len(image_bytes) > 8 * 1024 * 1024:
        await message.answer("Rasm 8 MB dan kichik bo‘lsin.")
        return
    await _sample_received(message, state, image_bytes, "image/jpeg")


@router.message(HandwritingStates.sample, F.document)
async def receive_sample_document(message: Message, state: FSMContext) -> None:
    document = message.document
    if not document or document.mime_type not in {"image/jpeg", "image/png", "image/webp"}:
        await message.answer("Hozircha namuna sifatida JPG, PNG yoki WEBP rasm faylini yuboring.")
        return
    if document.file_size and document.file_size > 8 * 1024 * 1024:
        await message.answer("Rasm 8 MB dan kichik bo‘lsin.")
        return
    buffer = await message.bot.download(document)
    if not buffer:
        await message.answer("Faylni yuklab bo‘lmadi. Qayta yuboring.")
        return
    await _sample_received(message, state, buffer.getvalue(), document.mime_type)


async def _sample_received(message: Message, state: FSMContext, image_bytes: bytes, mime: str) -> None:
    await state.update_data(sample_image=image_bytes, sample_mime=mime)
    await state.set_state(HandwritingStates.work_type)
    await message.answer(
        "✅ Namuna qabul qilindi. Qanday ish tayyorlaymiz?",
        reply_markup=_keyboard("work", [
            ("📝 Savollarga javob", "answers"),
            ("📚 Konspekt", "notes"),
            ("📄 Referat", "report"),
            ("🧪 Mustaqil ish", "independent"),
        ]),
    )


@router.message(HandwritingStates.sample)
async def invalid_sample(message: Message) -> None:
    await message.answer("Iltimos, namuna sifatida JPG, PNG yoki WEBP rasm yuboring.")


@router.callback_query(HandwritingStates.work_type, F.data.startswith("hand:work:"))
async def choose_work_type(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    labels = {"answers": "Savollarga javob", "notes": "Konspekt", "report": "Referat", "independent": "Mustaqil ish"}
    if value not in labels:
        await callback.answer("Tanlov noto‘g‘ri", show_alert=True)
        return
    await state.update_data(work_type=labels[value])
    await state.set_state(HandwritingStates.subject)
    await callback.answer()
    if callback.message:
        await callback.message.answer("📘 Qaysi fan? Fan nomini yozing.")


@router.message(HandwritingStates.subject)
async def receive_subject(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    if not value or len(value) > 120:
        await message.answer("Fan nomini 120 belgigacha yozing.")
        return
    await state.update_data(subject=value)
    await state.set_state(HandwritingStates.topic)
    await message.answer("🎯 Mavzuni yoki bilet/savol nomini yozing.")


@router.message(HandwritingStates.topic)
async def receive_topic(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    if not value or len(value) > 500:
        await message.answer("Mavzuni 500 belgigacha yozing.")
        return
    await state.update_data(topic=value)
    await state.set_state(HandwritingStates.instructions)
    await message.answer(
        "❓ Savollar yoki alohida talablaringizni yuboring. "
        "Agar qo‘shimcha talab bo‘lmasa, «Yo‘q» deb yozing."
    )


@router.message(HandwritingStates.instructions)
async def receive_instructions(message: Message, state: FSMContext) -> None:
    value = (message.text or "").strip()
    if not value or len(value) > 2000:
        await message.answer("Savol va talablarni 2000 belgigacha yozing.")
        return
    await state.update_data(instructions="" if value.lower() in {"yo‘q", "yo'q", "yoq", "нет", "no"} else value)
    await state.set_state(HandwritingStates.pages)
    await message.answer(
        "📄 Necha sahifa bo‘lsin?",
        reply_markup=_keyboard("pages", [("1 sahifa", "1"), ("2 sahifa", "2"), ("3 sahifa", "3"), ("5 sahifa", "5")]),
    )


@router.callback_query(HandwritingStates.pages, F.data.startswith("hand:pages:"))
async def choose_pages(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    if value not in {"1", "2", "3", "5"}:
        await callback.answer("Tanlov noto‘g‘ri", show_alert=True)
        return
    await state.update_data(pages=int(value))
    await state.set_state(HandwritingStates.language)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "🌐 Qaysi tilda yozilsin?",
            reply_markup=_keyboard("language", [("🇺🇿 O‘zbekcha", "Uzbek"), ("🇷🇺 Русский", "Russian"), ("🇬🇧 English", "English")]),
        )


@router.callback_query(HandwritingStates.language, F.data.startswith("hand:language:"))
async def choose_language(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    if value not in {"Uzbek", "Russian", "English"}:
        await callback.answer("Tanlov noto‘g‘ri", show_alert=True)
        return
    await state.update_data(language=value)
    await state.set_state(HandwritingStates.paper)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "📃 Qog‘oz turini tanlang:",
            reply_markup=_keyboard("paper", [("📄 Oqartirilgan A4", "plain"), ("📒 Chiziqli", "lined"), ("▦ Katakli", "grid")]),
        )


@router.callback_query(HandwritingStates.paper, F.data.startswith("hand:paper:"))
async def choose_paper(callback: CallbackQuery, state: FSMContext) -> None:
    value = (callback.data or "").rsplit(":", 1)[-1]
    if value not in {"plain", "lined", "grid"}:
        await callback.answer("Tanlov noto‘g‘ri", show_alert=True)
        return
    await state.update_data(paper=value)
    await state.set_state(HandwritingStates.ink)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "🖊 Ruchka rangini tanlang:",
            reply_markup=_keyboard("ink", [("🔵 Ko‘k ruchka", "blue"), ("⚫ Qora ruchka", "black")]),
        )


@router.callback_query(HandwritingStates.ink, F.data.startswith("hand:ink:"))
async def finish_handwriting(callback: CallbackQuery, state: FSMContext) -> None:
    ink = (callback.data or "").rsplit(":", 1)[-1]
    if ink not in {"blue", "black"}:
        await callback.answer("Tanlov noto‘g‘ri", show_alert=True)
        return
    data = await state.get_data()
    await state.clear()
    await callback.answer("Tayyorlanmoqda")
    if not callback.message:
        return

    status = await callback.message.answer(
        "⏳ <b>AI qo‘lyozma tayyorlamoqda...</b>\n"
        "Avval matn tuziladi, so‘ng namuna uslubiga mos sahifalar chiziladi. Bu biroz vaqt olishi mumkin."
    )
    try:
        service = HandwritingAIService()
        total = data["pages"]
        await status.edit_text("🔎 Mavzu bo‘yicha ishonchli manbalar izlanmoqda va matn tayyorlanmoqda...")
        page_texts, sources = await service.research_and_write_pages(
            subject=data["subject"],
            topic=data["topic"],
            instructions=data["instructions"],
            language=data["language"],
            total_pages=total,
            work_type=data["work_type"],
        )
        await status.edit_text("✍️ Matn tayyor. Endi namuna yozuv uslubida 4K sahifalar chizilmoqda...")
        for page_number, page_text in enumerate(page_texts, start=1):
            image = await service.generate_handwritten_page(
                text=page_text,
                reference_image=data["sample_image"],
                reference_mime=data["sample_mime"],
                ink=ink,
                paper=data["paper"],
            )
            await callback.message.answer_document(
                BufferedInputFile(image, filename=f"talaba_ai_qolyozma_{page_number}.jpg"),
                caption=f"✍️ Qo‘lda yozuv — {page_number}/{total}-sahifa · A4 · 4K",
            )
            await status.edit_text(f"⏳ {page_number}/{total} sahifa tayyorlandi...")
        final_message = (
            "✅ <b>Qo‘lyozma tayyor!</b>\\n"
            "AI mavzuni izlab o‘rgandi, matnni tuzdi va namuna yozuv uslubiga yaqin sahifalarni yaratdi.\\n\\n"
            "⚠️ AI yaratgan rasmdagi matn, ayniqsa formulalar va imloni topshirishdan oldin tekshirib chiqing."
        )
        if sources:
            final_message += "\\n\\n<b>Foydalanilgan manbalar:</b>\\n" + "\\n".join(
                f"• {source}" for source in sources[:5]
            )
        await status.edit_text(final_message, disable_web_page_preview=True)
    except Exception as exc:
        logger.exception("AI handwriting generation failed: %s", exc)
        await status.edit_text(
            "⚠️ Qo‘lyozma yaratishda xatolik yuz berdi. Birozdan keyin qayta urinib ko‘ring."
        )
