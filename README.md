# Talaba AI 🎓

Talabalar uchun AI akademik yordamchi Telegram bot.

## Dastlabki imkoniyatlar

- Referat va mustaqil ish yaratish (rejalashtirilgan)
- Qo'lda yozuv ko'rinishidagi hujjatlar (rejalashtirilgan)
- PDF va Word eksport (rejalashtirilgan)
- Prezentatsiya, konspekt va test generatori (rejalashtirilgan)
- Gemini API integratsiyasi
- Telegram orqali Premium so'rovlarini administrator qo'lda tasdiqlashi (rejalashtirilgan)

## Texnologiyalar

- Python 3.12+
- Aiogram 3
- FastAPI + Uvicorn
- Google Gemini Developer API
- python-docx / ReportLab

## Lokal ishga tushirish

1. Python 3.12 yoki yangiroq versiyasini o'rnating.
2. Virtual muhit yarating va faollashtiring:
   ```bash
   python -m venv .venv
   ```
3. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```
4. `.env.example` faylidan nusxa olib `.env` yarating va `BOT_TOKEN`, `ADMIN_ID`, `GEMINI_API_KEY` qiymatlarini kiriting.
5. Ishga tushiring:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```
6. Tekshirish: `http://localhost:8000/health`

## Render Web Service

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

Environment variables:
- `BOT_TOKEN`
- `ADMIN_ID`
- `GEMINI_API_KEY`
- `GEMINI_MODEL` (ixtiyoriy, default: `gemini-2.5-flash`)
- `APP_ENV` (ixtiyoriy)
- `LOG_LEVEL` (ixtiyoriy)

## Muhim xavfsizlik eslatmasi

Hech qachon haqiqiy API kalitlarini yoki bot tokenini GitHub'ga joylamang. Faqat Render Environment Variables va lokal `.env` faylidan foydalaning.

## Holat

Hozircha bu boshlang'ich karkas: Telegram start menyusi, Gemini xizmat qatlami va Render uchun health endpoint mavjud. Akademik generatorlar, hujjat renderi, ma'lumotlar bazasi va Premium admin oqimi keyingi bosqichlarda qo'shiladi.
