"""
Taxi Bot konfiguratsiyasi.
Barcha maxfiy ma'lumotlar .env fayldan yuklanadi.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent

# ── BOT ──────────────────────────────────────────────
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN .env faylda topilmadi!")

# ── ADMINLAR ─────────────────────────────────────────
BOT_ADMINS: list[int] = [
    int(x) for x in os.getenv("BOT_ADMINS", "").split(",") if x.strip()
]

# ── HAYDOVCHILAR GURUHI ──────────────────────────────
DRIVER_GROUP_ID: int = int(os.getenv("DRIVER_GROUP_ID", "0"))

# ── DATABASE (Railway PG* fallback bilan) ─────────────
DB_HOST: str = os.getenv("DB_HOST", os.getenv("PGHOST", "localhost"))
DB_PORT: int = int(os.getenv("DB_PORT", os.getenv("PGPORT", "5432")))
DB_NAME: str = os.getenv("DB_NAME", os.getenv("PGDATABASE", "taxi_bot"))
DB_USER: str = os.getenv("DB_USER", os.getenv("PGUSER", "postgres"))
DB_PASSWORD: str = os.getenv("DB_PASSWORD", os.getenv("PGPASSWORD", ""))

# ── RATE LIMITING ────────────────────────────────────
RATE_LIMIT_PER_SEC: int = 2
RATE_LIMIT_PER_10SEC: int = 10
RATE_WARNING_COOLDOWN: float = 30

# ── CACHE ────────────────────────────────────────────
CACHE_MAX_SIZE: int = 1000
CACHE_TTL_ROUTES: int = 3600
CACHE_TTL_STATS: int = 300

# ── BUYURTMA SOZLAMALARI ─────────────────────────────
MAX_PASSENGERS: int = 4
ORDER_EXPIRY_HOURS: int = 24
STALE_ORDER_CHECK_INTERVAL: int = 3600

# ── TIL ──────────────────────────────────────────────
DEFAULT_LANGUAGE: str = "uz_cyrillic"

# ── LOGGING ──────────────────────────────────────────
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
