"""
Muntazam vazifalar (scheduler).
Eskirgan buyurtmalarni tozalash.
"""

import asyncio
import logging

from config import ORDER_EXPIRY_HOURS, STALE_ORDER_CHECK_INTERVAL
from database.models.order import expire_stale_orders

logger = logging.getLogger(__name__)


async def stale_order_loop() -> None:
    """Eskirgan buyurtmalarni avtomatik expired qilish.

    Har STALE_ORDER_CHECK_INTERVAL sekundda tekshiradi.
    ORDER_EXPIRY_HOURS soatdan oshgan pending buyurtmalarni expired qiladi.
    """
    while True:
        await asyncio.sleep(STALE_ORDER_CHECK_INTERVAL)
        try:
            count = await expire_stale_orders(ORDER_EXPIRY_HOURS)
            if count:
                logger.info("Eskirgan buyurtmalar tozalandi: %d ta", count)
        except Exception as e:
            logger.error("Stale order cleanup xatosi: %s", e)
