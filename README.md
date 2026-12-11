# 🚕 Telegram Taxi Bot (Taksi Buyurtma Bot — aiogram 3)

Ochiq kodli **Telegram taxi bot** — shaharlararo va mahalliy taksi hamda pochta buyurtmalarini qabul qilish uchun yaratilgan **taksi buyurtma bot**. Loyiha Python 3.12, **aiogram 3** (`taxi bot aiogram`) va PostgreSQL (`asyncpg`) asosida ishlaydi: mijozlar bot orqali bir necha soniyada yo'nalish tanlab buyurtma beradi, buyurtmalar esa avtomatik ravishda haydovchilar guruhiga yuboriladi. Ushbu **taksi bot** o'zining tayyor admin paneli, ko'p tilli interfeysi va spamdan himoya tizimi bilan tezkor ishga tushirish uchun mo'ljallangan.

## ✨ Imkoniyatlar

### Mijozlar uchun
- **Taksi chaqirish:** yo'nalishni tanlash, telefon raqamini kiritish (format tekshiruvi bilan) va ixtiyoriy qo'shimcha ma'lumot qoldirish.
- **Pochta jo'natish:** yo'nalishni tanlash, jo'natma tavsifini (nima va taxminiy og'irligi) hamda telefon raqamini kiritib buyurtma berish.
- **Buyurtmalarim:** oxirgi buyurtmalar ro'yxati va ularning holatini ko'rish (`Kutilmoqda`, `Olingan`, `Tugatilgan`, `Bekor qilingan`, `Muddati o'tgan`).
- **Tilni almashtirish:** istalgan vaqtda O'zbek (Lotin) va O'zbek (Kirill) tillari o'rtasida o'tish.
- **Xavfsizlik va limitlar:** kunlik buyurtma limiti (kuniga 10 tagacha) va spamdan himoya (rate limiting).

### Haydovchilar guruhi uchun
- Yangi taksi va pochta buyurtmalari avtomatik tarzda belgilangan Telegram guruhiga (`DRIVER_GROUP_ID`) yuboriladi.
- Har bir buyurtma xabarida mijoz ismi, telefon raqami, yo'nalish, qo'shimcha izoh va Telegram profiliga havola bo'ladi.
- Bot guruhga faqat xabar yuboradi va guruhdagi begona xabarlarni qayta ishlamaydi.
- 24 soatdan oshgan kutilayotgan buyurtmalar avtomatik ravishda muddati o'tgan (`expired`) holatiga o'tkaziladi.

### Adminlar uchun
Adminlar uchun inline tugmali **Admin panel** hamda quyidagi matnli buyruqlar mavjud:
- `/stats` — kunlik, haftalik, oylik va umumiy statistika (eng faol haydovchi bilan)
- `/addroute` — yangi yo'nalish qo'shish (masalan: `/addroute Andijon Toshkent`)
- `/delroute` — yo'nalishni ID bo'yicha o'chirish (masalan: `/delroute 1`)
- `/routes` — barcha yo'nalishlar ro'yxatini ko'rish
- `/ban` — foydalanuvchini ID bo'yicha bloklash (masalan: `/ban 123456789`)
- `/unban` — foydalanuvchini blokdan chiqarish (masalan: `/unban 123456789`)
- `/broadcast` — barcha foydalanuvchilarga xabar yuborish (Telegram limitlarini hisobga olgan holda)
- `/drivers` — haydovchilar ro'yxati va ularning buyurtmalar soni
- `/orders` — oxirgi buyurtmalarni ko'rish (`/orders pending`, `/orders claimed`, `/orders all`)
- `/complete` — olingan buyurtmani tugatilgan deb belgilash (masalan: `/complete 1234`)
- `/cancel` — faol admin jarayonini (masalan, broadcast) bekor qilish

## 🌐 Tillar

Bot `locales/` papkasidagi JSON fayllar orqali ishlaydi va hozirda 2 ta yozuvni qo'llab-quvvatlaydi:
- **O'zbek (Lotin)** — `locales/uz_latin.json`
- **O'zbek (Kirill)** — `locales/uz_cyrillic.json` (standart til)

## 🛠 O'rnatish

Talablar: **Python 3.12+** va **PostgreSQL**.

1. Repozitoriyni klonlang:
   ```bash
   git clone https://github.com/aliiy-dev/telegram-taxi-bot.git
   cd telegram-taxi-bot
   ```

2. Virtual muhit (venv) yarating va faollashtiring:
   ```bash
   python -m venv venv
   # Linux / macOS:
   source venv/bin/activate
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   ```

3. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

4. `.env.example` faylini `.env` nomi bilan nusxalang va ma'lumotlarni to'ldiring:
   ```bash
   cp .env.example .env
   ```
   `.env` ichida quyidagi o'zgaruvchilarni kiriting:
   - `BOT_TOKEN` — `@BotFather` dan olingan bot tokeni
   - `BOT_ADMINS` — adminlarning Telegram ID lari (vergul bilan ajratilgan)
   - `DRIVER_GROUP_ID` — haydovchilar guruhi ID si (manfiy son, masalan `-100...`)
   - `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` — PostgreSQL ulanish ma'lumotlari

5. PostgreSQL da ma'lumotlar bazasini yarating (masalan, `taxi_bot`). Jadvallar va indekslar bot birinchi marta ishga tushganda avtomatik yaratiladi.

6. Botni ishga tushiring:
   ```bash
   python bot.py
   ```

## 🚀 Deploy

Loyiha **Railway** yoki istalgan **VPS** (Ubuntu/Debian) serveriga osongina joylashtiriladi:
- `Procfile` (`worker: python bot.py`) va `nixpacks.toml` (Python 3.12) fayllari tayyor holda kiritilgan.
- **Railway** da PostgreSQL servisini ulang va `BOT_TOKEN`, `BOT_ADMINS`, `DRIVER_GROUP_ID` o'zgaruvchilarini kiriting — bot Railway ning `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` o'zgaruvchilarini ham avtomatik o'qiydi.
- **VPS** da botni `systemd` yoki `screen`/`tmux` orqali `python bot.py` buyrug'i bilan doimiy ishlatib qo'yishingiz mumkin.

## ⚙️ Sozlash

- **Telefon raqamini almashtirish:** Loyihada namuna sifatida `+998 XX XXX XX XX` ko'rsatilgan. Uni o'zingizning dispetcher yoki haydovchi raqamingizga almashtiring:
  - `locales/uz_latin.json` (`welcome`)
  - `locales/uz_cyrillic.json` (`welcome`)
  - `utils/keyboards.py` (`DRIVER_PHONES_TEXT`)
- **Yo'nalishlar:** Adminlar `/addroute` buyrug'i yoki admin paneldagi **Yo'nalishlar** bo'limi orqali istalgan yo'nalishlarni qo'shishi va `/delroute` orqali o'chirishi mumkin. Baza bo'sh bo'lganda boshlang'ich namunaviy yo'nalishlar avtomatik qo'shiladi.

## 📁 Loyiha tuzilishi

- `handlers/` — `/start`, taksi buyurtma, pochta, menyu callbacklari va admin buyruqlari handlerlari
- `services/` — buyurtma va pochta yaratish hamda haydovchilar guruhiga yuborish logikasi
- `database/` — `asyncpg` connection pool, jadval migratsiyalari va CRUD modellari (`users`, `routes`, `drivers`, `orders`, `stats`)
- `middlewares/` — guruh filtri, rate limiting, foydalanuvchi ro'yxatga olish, ban tekshiruvi va til yuklash
- `utils/` — inline/reply klaviaturalar, `i18n` tarjima tizimi, telefon validatsiyasi, kesh, logging va eskirgan buyurtmalar scheduleri
- `locales/` — O'zbek (Lotin va Kirill) tillaridagi JSON tarjima fayllari
- `core/` — asosiy yadro moduli uchun paket

## 📄 Litsenziya

Ushbu loyiha **MIT** litsenziyasi ostida tarqatiladi.

---

## 🇬🇧 English Overview

**Telegram Taxi Bot** is an open-source taxi and parcel ordering bot built with **Python 3.12**, **aiogram 3**, and **PostgreSQL** (`asyncpg`).

### Key Features
- **Customers:** Place taxi or parcel delivery (`pochta`) orders via guided inline menus, validate phone numbers, add optional notes, view personal order history, and switch between Uzbek (Latin) and Uzbek (Cyrillic).
- **Drivers Group:** Incoming taxi and parcel orders are automatically forwarded to `DRIVER_GROUP_ID` with client contact details and Telegram links. Stale pending orders expire automatically after 24 hours.
- **Admins:** Built-in inline admin panel plus commands (`/stats`, `/addroute`, `/delroute`, `/routes`, `/ban`, `/unban`, `/broadcast`, `/drivers`, `/orders`, `/complete`, `/cancel`).
- **Protection:** Per-user sliding-window rate limiting, daily order limit (10/day), and user banning.

### Quick Start
```bash
git clone https://github.com/aliiy-dev/telegram-taxi-bot.git
cd telegram-taxi-bot
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env      # Fill BOT_TOKEN, BOT_ADMINS, DRIVER_GROUP_ID, DB_*
python bot.py
```

Ready for deployment on **Railway** (includes `Procfile` and `nixpacks.toml`) or any VPS. Replace the `+998 XX XXX XX XX` placeholder in `locales/*.json` and `utils/keyboards.py`, then manage routes via `/addroute`.

**License:** MIT
