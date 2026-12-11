"""
Drivers CRUD operatsiyalari.
"""

import logging
from database import db

logger = logging.getLogger(__name__)


async def ensure_driver_registered(
    user_id: int,
    username: str | None = None,
    full_name: str | None = None,
    phone: str | None = None,
) -> dict:
    """Haydovchini ro'yxatga olish (agar mavjud bo'lmasa)."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO drivers (user_id, username, full_name, phone)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (user_id) DO UPDATE SET
                username = COALESCE($2, drivers.username),
                full_name = COALESCE($3, drivers.full_name)
            RETURNING *;
            """,
            user_id, username, full_name, phone,
        )
        return dict(row)


async def get_driver_by_user_id(user_id: int) -> dict | None:
    """Haydovchini user_id bo'yicha olish."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM drivers WHERE user_id = $1;", user_id
        )
        return dict(row) if row else None


async def increment_driver_claims(user_id: int) -> None:
    """Haydovchi olingan buyurtmalar sonini oshirish."""
    async with db.pool.acquire() as conn:
        await conn.execute(
            "UPDATE drivers SET total_claimed = total_claimed + 1 WHERE user_id = $1;",
            user_id,
        )


async def get_all_drivers() -> list[dict]:
    """Barcha haydovchilar ro'yxati."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT d.*, u.is_banned
            FROM drivers d
            JOIN users u ON d.user_id = u.user_id
            ORDER BY d.total_claimed DESC;
            """
        )
        return [dict(row) for row in rows]


async def get_driver_count() -> int:
    """Jami haydovchilar soni."""
    async with db.pool.acquire() as conn:
        return await conn.fetchval(
            "SELECT COUNT(*) FROM drivers WHERE is_active = TRUE;"
        )
