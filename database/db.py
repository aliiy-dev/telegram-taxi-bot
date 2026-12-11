"""
PostgreSQL connection pool va jadval boshqaruvi.
"""

import logging
import asyncpg

from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

logger = logging.getLogger(__name__)

pool: asyncpg.Pool | None = None


async def create_pool() -> None:
    """Connection pool yaratish."""
    global pool
    try:
        pool = await asyncpg.create_pool(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            min_size=5,
            max_size=30,
            command_timeout=10,
            max_inactive_connection_lifetime=300,
        )
        logger.info("PostgreSQL pool yaratildi.")
    except Exception as e:
        logger.critical("PostgreSQL ulanish xatosi: %s", e)
        raise


async def close_pool() -> None:
    """Pool ni yopish."""
    global pool
    if pool:
        await pool.close()
        pool = None
        logger.info("PostgreSQL pool yopildi.")


async def init_tables() -> None:
    """Jadvallar va indekslarni yaratish."""
    if pool is None:
        raise RuntimeError("Pool yaratilmagan.")

    async with pool.acquire() as conn:
        # ── Users jadvali ────────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id         BIGINT PRIMARY KEY,
                username        VARCHAR(255),
                full_name       VARCHAR(255),
                phone           VARCHAR(32),
                language        VARCHAR(12) DEFAULT 'uz_cyrillic',
                is_banned       BOOLEAN DEFAULT FALSE,
                is_admin        BOOLEAN DEFAULT FALSE,
                created_at      TIMESTAMP DEFAULT NOW(),
                last_active_at  TIMESTAMP DEFAULT NOW()
            );
        """)

        # ── Routes jadvali ───────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS routes (
                route_id        SERIAL PRIMARY KEY,
                origin          VARCHAR(100) NOT NULL,
                destination     VARCHAR(100) NOT NULL,
                display_name    VARCHAR(200) NOT NULL,
                is_active       BOOLEAN DEFAULT TRUE,
                sort_order      INTEGER DEFAULT 0,
                created_at      TIMESTAMP DEFAULT NOW(),
                UNIQUE (origin, destination)
            );
        """)

        # ── Drivers jadvali ──────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS drivers (
                driver_id       SERIAL PRIMARY KEY,
                user_id         BIGINT NOT NULL UNIQUE REFERENCES users(user_id),
                username        VARCHAR(255),
                full_name       VARCHAR(255),
                phone           VARCHAR(32),
                is_active       BOOLEAN DEFAULT TRUE,
                total_claimed   INTEGER DEFAULT 0,
                joined_at       TIMESTAMP DEFAULT NOW()
            );
        """)

        # ── Orders jadvali ───────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id            SERIAL PRIMARY KEY,
                client_user_id      BIGINT NOT NULL REFERENCES users(user_id),
                route_id            INTEGER NOT NULL REFERENCES routes(route_id),
                client_name         VARCHAR(255) NOT NULL,
                client_phone        VARCHAR(32) NOT NULL,
                travel_time         VARCHAR(255) NOT NULL,
                passenger_count     SMALLINT NOT NULL DEFAULT 1,
                client_gender       VARCHAR(10),
                status              VARCHAR(20) NOT NULL DEFAULT 'pending',
                group_message_id    BIGINT,
                claimed_by_user_id  BIGINT REFERENCES users(user_id),
                claimed_at          TIMESTAMP,
                created_at          TIMESTAMP DEFAULT NOW(),
                updated_at          TIMESTAMP DEFAULT NOW()
            );
        """)

        # ── Order Log jadvali ────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS order_log (
                log_id          SERIAL PRIMARY KEY,
                order_id        INTEGER NOT NULL REFERENCES orders(order_id),
                action          VARCHAR(50) NOT NULL,
                actor_user_id   BIGINT,
                details         TEXT,
                created_at      TIMESTAMP DEFAULT NOW()
            );
        """)

        # ── Indekslar ────────────────────────────────
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_last_active ON users (last_active_at);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_phone ON users (phone) WHERE phone IS NOT NULL;"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_routes_active ON routes (is_active, sort_order);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_drivers_user_id ON drivers (user_id);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_drivers_active ON drivers (is_active) WHERE is_active = TRUE;"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_client ON orders (client_user_id, created_at DESC);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_claimed_by ON orders (claimed_by_user_id) WHERE claimed_by_user_id IS NOT NULL;"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_group_msg ON orders (group_message_id) WHERE group_message_id IS NOT NULL;"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_created ON orders (created_at);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_pending ON orders (status, created_at) WHERE status = 'pending';"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_order_log_order ON order_log (order_id, created_at);"
        )

        # ── Pochta uchun yangi ustunlar (migration) ───
        await conn.execute("""
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'orders' AND column_name = 'order_type'
                ) THEN
                    ALTER TABLE orders ADD COLUMN order_type VARCHAR(20) NOT NULL DEFAULT 'taxi';
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'orders' AND column_name = 'description'
                ) THEN
                    ALTER TABLE orders ADD COLUMN description TEXT;
                END IF;
            END $$;
        """)

        # ── order_type indeksi ──────────────────────────
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_type ON orders (order_type);"
        )

        logger.info("Jadvallar va indekslar tayyor.")


async def seed_default_routes() -> None:
    """Boshlang'ich yo'nalishlarni qo'shish (agar bo'sh bo'lsa)."""
    if pool is None:
        return

    async with pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM routes;")
        if count == 0:
            await conn.execute("""
                INSERT INTO routes (origin, destination, display_name, sort_order) VALUES
                    ('Andijon', 'Toshkent', 'Andijon → Toshkent', 1),
                    ('Toshkent', 'Andijon', 'Toshkent → Andijon', 2)
                ON CONFLICT DO NOTHING;
            """)
            logger.info("Boshlang'ich yo'nalishlar qo'shildi.")
