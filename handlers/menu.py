from aiogram import F, Router
from aiogram.types import CallbackQuery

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
async def service_placeholder(callback: CallbackQuery) -> None:
    service_key = (callback.data or "").split(":", maxsplit=1)[-1]
    service_name = SERVICE_LABELS.get(service_key, "Tanlangan xizmat")
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📌 <b>{service_name}</b> moduli tanlandi.\n\n"
            "Bu modul keyingi ishlab chiqish bosqichida ishga tushiriladi."
        )


@router.callback_query(F.data == "premium:open")
async def premium_placeholder(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "👑 <b>Talaba AI Premium</b>\n\n"
            "7 kunlik va 30 kunlik tariflar tez orada shu yerda ko'rsatiladi."
        )
