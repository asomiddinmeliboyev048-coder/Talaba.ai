from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from handlers.generation import begin_generation
from handlers.handwriting import begin_handwriting

router = Router(name="menu")

SERVICE_LABELS = {
    "referat": "Referat",
    "independent_work": "Mustaqil ish",
    "handwriting": "Qo'lda yozuv",
    "documents": "PDF / Word",
    "presentation": "Prezentatsiya",
    "summary": "Konspekt",
    "quiz": "Test generatori",
}


@router.callback_query(F.data.startswith("service:"))
async def service_selected(callback: CallbackQuery, state: FSMContext) -> None:
    service_key = (callback.data or "").split(":", maxsplit=1)[-1]
    if service_key in {"referat", "independent_work"}:
        await callback.answer()
        if callback.message:
            await begin_generation(callback.message, service_key, state)
        return
    if service_key == "handwriting":
        await callback.answer()
        if callback.message:
            await begin_handwriting(callback.message, state)
        return

    service_name = SERVICE_LABELS.get(service_key, "Tanlangan xizmat")
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📌 <b>{service_name}</b> moduli hozir ishlab chiqilmoqda. "
            "Hozircha Referat, Mustaqil ish va Qo'lda yozuv xizmatlaridan foydalanishingiz mumkin."
        )


@router.callback_query(F.data == "premium:open")
async def premium_placeholder(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "👑 <b>Talaba AI Premium</b>\n\n"
            "Premium tariflari va administrator orqali to'lovni tasdiqlash "
            "moduli keyingi bosqichda ishga tushiriladi."
        )
