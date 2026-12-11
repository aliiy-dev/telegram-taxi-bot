"""
Routes CRUD operatsiyalari.
"""

import logging
from database import db

logger = logging.getLogger(__name__)


async def get_active_routes() -> list[dict]:
    """Barcha faol yo'nalishlarni olish."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM routes WHERE is_active = TRUE ORDER BY sort_order, route_id;"
        )
        return [dict(row) for row in rows]


async def get_all_routes() -> list[dict]:
    """Barcha yo'nalishlarni olish (admin uchun)."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM routes ORDER BY sort_order, route_id;"
        )
        return [dict(row) for row in rows]


async def get_route(route_id: int) -> dict | None:
    """Yo'nalishni ID bo'yicha olish."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM routes WHERE route_id = $1;", route_id
        )
        return dict(row) if row else None


async def add_route(origin: str, destination: str) -> dict | None:
    """Yangi yo'nalish qo'shish. None qaytaradi agar mavjud bo'lsa."""
    display_name = f"{origin} → {destination}"
    async with db.pool.acquire() as conn:
        try:
            row = await conn.fetchrow(
                """
                INSERT INTO routes (origin, destination, display_name)
                VALUES ($1, $2, $3)
                RETURNING *;
                """,
                origin, destination, display_name,
            )
            return dict(row)
        except Exception:
            # UNIQUE constraint violation
            return None


async def toggle_route(route_id: int, is_active: bool) -> bool:
    """Yo'nalishni faollashtirish/o'chirish."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            "UPDATE routes SET is_active = $2 WHERE route_id = $1;",
            route_id, is_active,
        )
        return result.split()[-1] != "0"


async def delete_route(route_id: int) -> bool:
    """Yo'nalishni o'chirish (deactivate)."""
    return await toggle_route(route_id, False)
