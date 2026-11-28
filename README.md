# Talaba AI 🎓

Talabalar uchun AI akademik yordamchi Telegram bot.

## Ishlayotgan imkoniyatlar

- Telegram botning start menyusi.
- Referat va Mustaqil ish uchun bosqichma-bosqich so'rov.
- Google Gemini API orqali matn yaratish.
- Natijani PDF va Word (DOCX) formatida olish.
- Qo'lda yozuv: foydalanuvchi yuborgan JPG/PNG/WEBP namunasidan yozuv uslubini tahlil qilib, Gemini yordamida qo'lda yozilgandek A4 sahifalar yaratish.
- Mavzu, fan yoki bilet savollari bo'yicha Google Search grounding orqali ma'lumot izlash, matnni sahifalarga ajratish va manbalarni ko'rsatish.
- Ish turi, fan, mavzu, savollar, sahifalar soni, til, qog'oz turi va ruchka rangini tugmalar/bosqichlar orqali tanlash.
- Nano Banana 2.1 yordamida native 4K tasvir yaratish va har bir sahifani yuqori sifatli JPEG hujjat sifatida yuborish.
- Render Web Service uchun FastAPI health endpoint.

## Rejalashtirilgan imkoniyatlar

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
- python-docx / ReportLab / Pillow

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
5. `.env` ichida `BOT_TOKEN`, `ADMIN_ID` va `GEMINI_API_KEY` qiymatlarini kiriting.
6. Ishga tushiring:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```
7. Tekshirish: `http://localhost:8000/health`

## Render Web Service

- Service type: **Web Service**
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

Render Environment Variables:
- `BOT_TOKEN`
- `ADMIN_ID`
- `GEMINI_API_KEY`
- `GEMINI_MODEL` (ixtiyoriy)
- `HANDWRITING_IMAGE_MODEL` (ixtiyoriy, standart: `gemini-3.1-flash-lite-image`)
- `APP_ENV=production`
- `LOG_LEVEL=INFO`

FastAPI health server va Telegram polling bitta Web Service jarayonida ishlaydi. Shu sababli alohida Background Worker kerak emas. UptimeRobot `/health` manzilini tekshirishi mumkin, ammo Render tarifining uyqu/ishlash cheklovlarini bekor qilmaydi.

## Testlar

```bash
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions har bir push va pull requestda Python compile hamda testlarni bajaradi.

## Muhim xavfsizlik eslatmasi

Hech qachon haqiqiy API kalitlari yoki bot tokenini GitHub'ga joylamang. Faqat lokal `.env` (Git ignore qilingan) va Render Environment Variables orqali foydalaning.

Gemini bepul tarifining modelga bog'liq RPM/TPM/RPD limitlari bor. Limit tugaganda bot foydalanuvchiga qayta urinib ko'rish kerakligini bildiradi.

## Hozirgi holat

Referat, Mustaqil ish va namuna asosida AI qo'lyozma yaratish modullari mavjud. AI yaratgan qo'lyozma rasmlaridagi matnni topshirishdan oldin tekshirish tavsiya etiladi. Prezentatsiya, konspekt, test generatori va Premium to'lov oqimi keyingi bosqichlarda ishlab chiqiladi.
