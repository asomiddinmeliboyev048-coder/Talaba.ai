# Talaba AI 🎓

Talabalar uchun AI akademik yordamchi Telegram bot.

## Ishlayotgan imkoniyatlar

- Telegram botning start menyusi.
- Referat yaratish uchun bosqichma-bosqich so'rov.
- Mustaqil ish yaratish uchun bosqichma-bosqich so'rov.
- Google Gemini API orqali matn yaratish.
- Natijani PDF va Word (DOCX) formatida olish.
- Render Web Service uchun FastAPI health endpoint.

## Rejalashtirilgan imkoniyatlar

- Realistik va oddiy handwriting rejimlari.
- Prezentatsiya, konspekt va test generatori.
- Rasm/PDF topshiriqlarini tahlil qilish.
- Supabase orqali foydalanuvchi va fayl tarixini saqlash.
- Administrator tomonidan chekni qo'lda tekshirish orqali Premium faollashtirish.
- Tariflar, limitlar, broadcast va statistika paneli.

## Texnologiyalar

- Python 3.12+
- Aiogram 3 (Telegram bot)
- FastAPI + Uvicorn (Render health server)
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
4. `.env.example` faylidan nusxa olib `.env` yarating.
5. `.env` ichida quyidagilarni to'ldiring:
   - `BOT_TOKEN` — BotFather tokeni
   - `ADMIN_ID` — administrator Telegram ID
   - `GEMINI_API_KEY` — Google AI Studio API key
   - `GEMINI_MODEL` — ixtiyoriy, default `gemini-2.5-flash`
6. Ishga tushiring:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```
7. Tekshirish: `http://localhost:8000/health`

## Render Web Service

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

Render Environment Variables:
- `BOT_TOKEN`
- `ADMIN_ID`
- `GEMINI_API_KEY`
- `GEMINI_MODEL` (ixtiyoriy)
- `APP_ENV=production`
- `LOG_LEVEL=INFO`

## Testlar

Lokal testlar:
```bash
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions har bir push va pull requestda Python compile hamda testlarni bajaradi.

## Muhim xavfsizlik eslatmasi

Hech qachon haqiqiy API kalitlari yoki bot tokenini GitHub'ga joylamang. Faqat lokal `.env` (Git ignore qilingan) va Render Environment Variables orqali foydalaning.

Gemini bepul tarifining modelga bog'liq RPM/TPM/RPD limitlari bor. Limit tugaganda bot foydalanuvchiga qayta urinib ko'rish kerakligini bildiradi.

## Hozirgi holat

Bu MVPning birinchi ishlaydigan bosqichi. Faqat Referat va Mustaqil ish generatorlari Gemini bilan hujjat yaratadi. Boshqa menyu bo'limlari hali ishlab chiqilmoqda.
