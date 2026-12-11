"""
Users CRUD operatsiyalari.
"""

import logging
from database import db

logger = logging.getLogger(__name__)


async def upsert_user(
    user_id: int,
    username: str | None = None,
    full_name: str | None = None,
    language: str | None = None,
) -> dict:
    """Foydalanuvchini yaratish yoki yangilash."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO users (user_id, username, full_name, language)
            VALUES ($1, $2, $3, COALESCE($4, 'uz_cyrillic'))
            ON CONFLICT (user_id) DO UPDATE SET
                username = COALESCE($2, users.username),
                full_name = COALESCE($3, users.full_name),
                last_active_at = NOW()
            RETURNING *;
            """,
            user_id, username, full_name, language,
        )
        return dict(row)


async def get_user(user_id: int) -> dict | None:
    """Foydalanuvchini ID bo'yicha olish."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM users WHERE user_id = $1;", user_id
        )
        return dict(row) if row else None


_VALID_LANGUAGES = {"uz_latin", "uz_cyrillic"}


async def update_language(user_id: int, language: str) -> None:
    """Foydalanuvchi tilini o'zgartirish."""
    if language not in _VALID_LANGUAGES:
        logger.warning("Noto'g'ri til so'rovi: %s (user %d)", language, user_id)
        return
    async with db.pool.acquire() as conn:
        await conn.execute(
            "UPDATE users SET language = $2 WHERE user_id = $1;",
            user_id, language,
        )


async def update_phone(user_id: int, phone: str) -> None:
    """Foydalanuvchi telefonini saqlash."""
    async with db.pool.acquire() as conn:
        await conn.execute(
            "UPDATE users SET phone = $2 WHERE user_id = $1;",
            user_id, phone,
        )


async def ban_user(user_id: int) -> bool:
    """Foydalanuvchini bloklash. True qaytaradi agar muvaffaqiyatli."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            "UPDATE users SET is_banned = TRUE WHERE user_id = $1 AND is_banned = FALSE;",
            user_id,
        )
        return result.split()[-1] != "0"


async def unban_user(user_id: int) -> bool:
    """Foydalanuvchini blokdan chiqarish."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            "UPDATE users SET is_banned = FALSE WHERE user_id = $1 AND is_banned = TRUE;",
            user_id,
        )
        return result.split()[-1] != "0"


async def get_all_user_ids() -> list[int]:
    """Barcha aktiv foydalanuvchilar ID ro'yxati (broadcast uchun)."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT user_id FROM users WHERE is_banned = FALSE;"
        )
        return [row["user_id"] for row in rows]


async def get_user_count() -> int:
    """Jami foydalanuvchilar soni."""
    async with db.pool.acquire() as conn:
        return await conn.fetchval("SELECT COUNT(*) FROM users;")


async def get_recent_users(limit: int = 10) -> list[dict]:
    """Oxirgi qo'shilgan foydalanuvchilar."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT user_id, username, full_name, created_at
            FROM users
            ORDER BY created_at DESC
            LIMIT $1;
            """,
            limit,
        )
        return [dict(row) for row in rows]
