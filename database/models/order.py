"""
Orders CRUD operatsiyalari.
Atomic claiming bilan race condition oldini olish.
"""

import logging
from database import db
from core.enums import OrderStatus

logger = logging.getLogger(__name__)


async def count_today_orders(client_user_id: int) -> int:
    """Bugungi buyurtmalar sonini hisoblash (kunlik limit uchun)."""
    async with db.pool.acquire() as conn:
        return await conn.fetchval(
            """
            SELECT COUNT(*) FROM orders
            WHERE client_user_id = $1
            AND created_at >= CURRENT_DATE;
            """,
            client_user_id,
        )


async def create_order(
    client_user_id: int,
    route_id: int,
    client_name: str,
    client_phone: str,
    travel_time: str,
    passenger_count: int,
    client_gender: str | None = None,
    order_type: str = "taxi",
    description: str | None = None,
) -> dict:
    """Yangi buyurtma yaratish."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO orders (
                client_user_id, route_id, client_name, client_phone,
                travel_time, passenger_count, client_gender, status,
                order_type, description
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING *;
            """,
            client_user_id, route_id, client_name, client_phone,
            travel_time, passenger_count, client_gender,
            OrderStatus.PENDING.value,
            order_type, description,
        )

        # Log yaratish
        await conn.execute(
            "INSERT INTO order_log (order_id, action, actor_user_id) VALUES ($1, 'created', $2);",
            row["order_id"], client_user_id,
        )

        return dict(row)


async def set_group_message_id(order_id: int, message_id: int) -> None:
    """Buyurtmaga guruh xabar ID ni saqlash."""
    async with db.pool.acquire() as conn:
        await conn.execute(
            "UPDATE orders SET group_message_id = $2, updated_at = NOW() WHERE order_id = $1;",
            order_id, message_id,
        )


async def get_order_by_group_message(message_id: int) -> dict | None:
    """Guruh xabar ID bo'yicha buyurtmani topish."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM orders WHERE group_message_id = $1;",
            message_id,
        )
        return dict(row) if row else None


async def claim_order(order_id: int, driver_user_id: int) -> bool:
    """Buyurtmani atomic tarzda olish. True qaytaradi agar muvaffaqiyatli.

    WHERE status = 'pending' sharti orqali faqat birinchi haydovchi yutadi.
    """
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            """
            UPDATE orders
            SET status = $3,
                claimed_by_user_id = $2,
                claimed_at = NOW(),
                updated_at = NOW()
            WHERE order_id = $1 AND status = 'pending';
            """,
            order_id, driver_user_id, OrderStatus.CLAIMED.value,
        )
        changed = int(result.split()[-1]) > 0

        if changed:
            # Log yozish
            await conn.execute(
                "INSERT INTO order_log (order_id, action, actor_user_id) VALUES ($1, 'claimed', $2);",
                order_id, driver_user_id,
            )

        return changed


async def cancel_order(order_id: int, actor_user_id: int) -> bool:
    """Buyurtmani bekor qilish."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            """
            UPDATE orders
            SET status = $2, updated_at = NOW()
            WHERE order_id = $1 AND status = 'pending';
            """,
            order_id, OrderStatus.CANCELLED.value,
        )
        changed = int(result.split()[-1]) > 0

        if changed:
            await conn.execute(
                "INSERT INTO order_log (order_id, action, actor_user_id) VALUES ($1, 'cancelled', $2);",
                order_id, actor_user_id,
            )

        return changed


async def complete_order(order_id: int, actor_user_id: int) -> bool:
    """Buyurtmani tugatish (admin uchun)."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            """
            UPDATE orders
            SET status = $2, updated_at = NOW()
            WHERE order_id = $1 AND status = 'claimed';
            """,
            order_id, OrderStatus.COMPLETED.value,
        )
        changed = int(result.split()[-1]) > 0

        if changed:
            await conn.execute(
                "INSERT INTO order_log (order_id, action, actor_user_id) VALUES ($1, 'completed', $2);",
                order_id, actor_user_id,
            )

        return changed


async def get_client_orders(client_user_id: int, limit: int = 10) -> list[dict]:
    """Klientning oxirgi buyurtmalari."""
    async with db.pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT o.*, r.display_name as route_name
            FROM orders o
            JOIN routes r ON o.route_id = r.route_id
            WHERE o.client_user_id = $1
            ORDER BY o.created_at DESC
            LIMIT $2;
            """,
            client_user_id, limit,
        )
        return [dict(row) for row in rows]


async def get_recent_orders(
    status: str | None = None, limit: int = 20
) -> list[dict]:
    """Oxirgi buyurtmalar (admin uchun)."""
    async with db.pool.acquire() as conn:
        if status:
            rows = await conn.fetch(
                """
                SELECT o.*, r.display_name as route_name,
                       u.full_name as client_full_name
                FROM orders o
                JOIN routes r ON o.route_id = r.route_id
                JOIN users u ON o.client_user_id = u.user_id
                WHERE o.status = $1
                ORDER BY o.created_at DESC
                LIMIT $2;
                """,
                status, limit,
            )
        else:
            rows = await conn.fetch(
                """
                SELECT o.*, r.display_name as route_name,
                       u.full_name as client_full_name
                FROM orders o
                JOIN routes r ON o.route_id = r.route_id
                JOIN users u ON o.client_user_id = u.user_id
                ORDER BY o.created_at DESC
                LIMIT $1;
                """,
                limit,
            )
        return [dict(row) for row in rows]


async def expire_stale_orders(expiry_hours: int) -> int:
    """Eskirgan buyurtmalarni expired qilish."""
    async with db.pool.acquire() as conn:
        result = await conn.execute(
            """
            UPDATE orders SET status = 'expired', updated_at = NOW()
            WHERE status = 'pending'
            AND created_at < NOW() - INTERVAL '1 hour' * $1;
            """,
            expiry_hours,
        )
        return int(result.split()[-1])
