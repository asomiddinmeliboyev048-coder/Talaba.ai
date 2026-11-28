import asyncio
import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from handlers.states import GenerationStates
from services.document_service import build_docx, build_pdf
from services.gemini import GeminiService

router = Router(name="generation")
logger = logging.getLogger(__name__)

SERVICE_NAMES = {
    "referat": "Referat",
    "independent_work": "Mustaqil ish",
}


def choice_keyboard(prefix: str, choices: list[tuple[str, str]]):
    builder = InlineKeyboardBuilder()
    for label, value in choices:
        builder.add(InlineKeyboardButton(text=label, callback_data=f"{prefix}:{value}"))
    builder.adjust(2)
    return builder.as_markup()


async def begin_generation(message: Message, service_key: str, state: FSMContext | None = None):
    if state is not None:
        await state.clear()
    else:
        # State is supplied by the menu handler in normal operation.
        pass
    await message.answer(
        f"📝 <b>{SERVICE_NAMES[service_key]}</b> tayyorlaymiz.\n\n"
        "1/4. Ish mavzusini yuboring.\n"
        "Masalan: Kiberxavfsizlikda sun'iy intellektning o'rni."
    )


@router.callback_query(F.data.startswith("generate:"))
async def start_generation_callback(callback: CallbackQuery, state: FSMContext) -> None:
    service_key = (callback.data or "").split(":", 1)[1]
    if service_key not in SERVICE_NAMES:
        await callback.answer("Noma'lum xizmat", show_alert=True)
        return
    await state.clear()
    await state.update_data(service_key=service_key)
    await state.set_state(GenerationStates.topic)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📝 <b>{SERVICE_NAMES[service_key]}</b> tayyorlaymiz.\n\n"
            "1/4. Ish mavzusini yuboring."
        )


@router.message(GenerationStates.topic)
async def receive_topic(message: Message, state: FSMContext) -> None:
    topic = (message.text or "").strip()
    if len(topic) < 4:
        await message.answer("Mavzuni biroz batafsilroq yozing.")
        return
    if len(topic) > 300:
        await message.answer("Mavzu 300 belgidan oshmasin. Qisqaroq yozib yuboring.")
        return
    await state.update_data(topic=topic)
    await state.set_state(GenerationStates.subject)
    await message.answer("2/4. Fan nomini kiriting. Masalan: Axborot xavfsizligi.")


@router.message(GenerationStates.subject)
async def receive_subject(message: Message, state: FSMContext) -> None:
    subject = (message.text or "").strip()
    if len(subject) < 2 or len(subject) > 120:
        await message.answer("Fan nomini 2–120 belgi oralig'ida kiriting.")
        return
    await state.update_data(subject=subject)
    await state.set_state(GenerationStates.pages)
    await message.answer("3/4. Necha sahifalik ish kerak? 1 dan 20 gacha son yuboring.")


@router.message(GenerationStates.pages)
async def receive_pages(message: Message, state: FSMContext) -> None:
    try:
        pages = int((message.text or "").strip())
    except ValueError:
        await message.answer("Iltimos, sahifalar sonini raqam bilan yuboring (1–20).")
        return
    if not 1 <= pages <= 20:
        await message.answer("Sahifalar soni 1 dan 20 gacha bo'lishi kerak.")
        return
    await state.update_data(pages=pages)
    await state.set_state(GenerationStates.language)
    await message.answer(
        "4/4. Ish tilini tanlang:",
        reply_markup=choice_keyboard("language", [
            ("🇺🇿 O'zbekcha", "uz"),
            ("🇷🇺 Русский", "ru"),
            ("🇬🇧 English", "en"),
        ]),
    )


@router.callback_query(GenerationStates.language, F.data.startswith("language:"))
async def receive_language(callback: CallbackQuery, state: FSMContext) -> None:
    language = (callback.data or "").split(":", 1)[1]
    if language not in {"uz", "ru", "en"}:
        await callback.answer("Til tanlovi noto'g'ri", show_alert=True)
        return
    await state.update_data(language=language)
    await state.set_state(GenerationStates.output_format)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Natijani qaysi formatda olishni xohlaysiz?",
            reply_markup=choice_keyboard("format", [
                ("📄 PDF", "pdf"),
                ("📝 Word", "docx"),
                ("📦 PDF + Word", "both"),
            ]),
        )


def build_prompt(data: dict) -> str:
    language_names = {"uz": "Uzbek (Latin)", "ru": "Russian", "en": "English"}
    pages = data["pages"]
    service = SERVICE_NAMES[data["service_key"]]
    target_words = pages * 260
    return f"""
You are an academic writing assistant. Prepare a clear draft for a student's
{service.lower()} in {language_names[data['language']]}.

Topic: {data['topic']}
Subject: {data['subject']}
Requested length: about {pages} A4 pages, approximately {target_words} words.

Requirements:
- Use a clear academic but understandable student-level style.
- Structure the work with a title, plan, introduction, numbered main sections,
  conclusion, and a references/sources section.
- Keep paragraphs coherent and avoid repeating the same idea.
- Explain technical terms and give relevant examples.
- Do not invent quotations, statistics, URLs, authors, book titles, or publication data.
- If exact bibliographic details are uncertain, list source categories or official
  websites to verify instead of fabricating a citation.
- Output plain text only. Put each heading on its own line.
- Use standard apostrophes in Uzbek Latin text (o' and g') rather than decorative
  apostrophe characters, to maximize compatibility with document fonts.
- Do not claim the draft is guaranteed to meet a teacher's rubric.
- End with a short note reminding the student to verify sources and adapt the draft.
""".strip()


@router.callback_query(GenerationStates.output_format, F.data.startswith("format:"))
async def generate_document(callback: CallbackQuery, state: FSMContext) -> None:
    output_format = (callback.data or "").split(":", 1)[1]
    if output_format not in {"pdf", "docx", "both"}:
        await callback.answer("Format tanlovi noto'g'ri", show_alert=True)
        return

    data = await state.get_data()
    await state.clear()
    await callback.answer("Tayyorlash boshlandi")
    if not callback.message:
        return

    status = await callback.message.answer(
        "⏳ <b>AI material tayyorlamoqda...</b>\n"
        "Mavzu va sahifalar soniga qarab bu biroz vaqt olishi mumkin."
    )

    try:
        service = GeminiService()
        generated_text = await service.generate_text(build_prompt(data))
        title = data["topic"]
        files = []
        if output_format in {"docx", "both"}:
            docx_bytes = await asyncio.to_thread(build_docx, title, generated_text)
            files.append(BufferedInputFile(docx_bytes, filename="talaba_ai_ish.docx"))
        if output_format in {"pdf", "both"}:
            pdf_bytes = await asyncio.to_thread(build_pdf, title, generated_text)
            files.append(BufferedInputFile(pdf_bytes, filename="talaba_ai_ish.pdf"))

        await status.edit_text("✅ <b>Hujjatingiz tayyor!</b>")
        for document in files:
            await callback.message.answer_document(
                document=document,
                caption=(
                    f"📚 {SERVICE_NAMES[data['service_key']]}\n"
                    f"📌 {title}\n\n"
                    "Eslatma: topshirishdan oldin matnni o'qib chiqing, "
                    "manbalarni tekshiring va ustozingiz talablariga moslang."
                ),
            )
    except Exception as exc:
        logger.exception("Document generation failed: %s", exc)
        error_text = str(exc).lower()
        if "429" in error_text or "resource_exhausted" in error_text or "quota" in error_text:
            user_message = (
                "Gemini API bepul tarifining vaqtinchalik limiti tugagan. "
                "Biroz kutib qayta urinib ko'ring."
            )
        elif "gemini_api_key" in error_text or "api key" in error_text:
            user_message = "Gemini API kaliti sozlanmagan yoki noto'g'ri. Administratorga xabar bering."
        else:
            user_message = "Hujjat yaratishda xatolik yuz berdi. Birozdan keyin qayta urinib ko'ring."
        await status.edit_text(f"⚠️ {user_message}")
