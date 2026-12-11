"""
Statistika query'lari.
"""

from database import db


async def get_daily_stats() -> dict:
    """Bugungi statistika."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE status = 'claimed') as claimed,
                COUNT(*) FILTER (WHERE status = 'pending') as pending,
                COUNT(*) FILTER (WHERE status = 'cancelled') as cancelled,
                COUNT(*) FILTER (WHERE status = 'expired') as expired,
                COUNT(*) FILTER (WHERE status = 'completed') as completed
            FROM orders
            WHERE created_at >= CURRENT_DATE;
        """)
        return dict(row)


async def get_weekly_stats() -> dict:
    """Haftalik statistika."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE status = 'claimed') as claimed,
                COUNT(*) FILTER (WHERE status = 'pending') as pending,
                COUNT(*) FILTER (WHERE status = 'cancelled') as cancelled,
                COUNT(*) FILTER (WHERE status = 'expired') as expired,
                COUNT(*) FILTER (WHERE status = 'completed') as completed
            FROM orders
            WHERE created_at >= CURRENT_DATE - INTERVAL '7 days';
        """)
        return dict(row)


async def get_monthly_stats() -> dict:
    """Oylik statistika."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE status = 'claimed') as claimed,
                COUNT(*) FILTER (WHERE status = 'pending') as pending,
                COUNT(*) FILTER (WHERE status = 'cancelled') as cancelled,
                COUNT(*) FILTER (WHERE status = 'expired') as expired,
                COUNT(*) FILTER (WHERE status = 'completed') as completed
            FROM orders
            WHERE created_at >= CURRENT_DATE - INTERVAL '30 days';
        """)
        return dict(row)


async def get_total_stats() -> dict:
    """Umumiy statistika."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE status = 'claimed') as claimed,
                COUNT(*) FILTER (WHERE status = 'completed') as completed
            FROM orders;
        """)
        return dict(row)


async def get_top_driver(days: int = 7) -> dict | None:
    """Eng faol haydovchi (oxirgi N kun)."""
    async with db.pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT
                d.username, d.full_name, COUNT(*) as claim_count
            FROM orders o
            JOIN drivers d ON o.claimed_by_user_id = d.user_id
            WHERE o.status IN ('claimed', 'completed')
            AND o.claimed_at >= CURRENT_DATE - INTERVAL '1 day' * $1
            GROUP BY d.user_id, d.username, d.full_name
            ORDER BY claim_count DESC
            LIMIT 1;
        """, days)
        return dict(row) if row else None
