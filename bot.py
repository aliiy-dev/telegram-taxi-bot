"""
Taxi Bot — Asosiy entry point.
Haydovchilar koordinatsiya boti.
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ErrorEvent

import config
from utils.logger import setup_logging
from utils.i18n import load_translations
from utils.scheduler import stale_order_loop
from database.db import create_pool, close_pool, init_tables, seed_default_routes

from middlewares.group_filter import GroupFilterMiddleware
from middlewares.throttle import ThrottleMiddleware
from middlewares.auth import AuthMiddleware
from middlewares.ban_check import BanCheckMiddleware
from middlewares.locale import LocaleMiddleware

from handlers import start, order, pochta, admin, callbacks, catchall

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot) -> None:
    """Bot ishga tushganda."""
    await create_pool()
    await init_tables()
    await seed_default_routes()
    load_translations()

    # Eskirgan buyurtmalar scheduler
    asyncio.create_task(stale_order_loop())

    me = await bot.me()
    logger.info("Bot ishga tushdi: @%s", me.username)


async def on_shutdown(bot: Bot) -> None:
    """Bot to'xtaganda."""
    await close_pool()
    logger.info("Bot to'xtadi.")


async def main() -> None:
    """Asosiy funksiya."""
    setup_logging()

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # ── Middleware stack (tartib muhim!) ──────────────
    # 1. Guruh filtri — faqat private xabarlarni o'tkazadi
    dp.message.middleware(GroupFilterMiddleware())

    # 2. Rate limiting — spam oldini olish
    dp.message.middleware(ThrottleMiddleware())
    dp.callback_query.middleware(ThrottleMiddleware())

    # 3. Auth — foydalanuvchini DB ga yozish
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # 4. Ban tekshirish
    dp.message.middleware(BanCheckMiddleware())
    dp.callback_query.middleware(BanCheckMiddleware())

    # 5. Til o'rnatish
    dp.message.middleware(LocaleMiddleware())
    dp.callback_query.middleware(LocaleMiddleware())

    # ── Router stack (tartib muhim!) ─────────────────
    dp.include_router(admin.router)       # Admin buyruqlari birinchi
    dp.include_router(start.router)       # /start, til, menyu
    dp.include_router(order.router)       # Buyurtma FSM
    dp.include_router(pochta.router)     # Pochta FSM
    dp.include_router(callbacks.router)   # Menyu callback'lari
    dp.include_router(catchall.router)    # Catchall oxirda

    # ── Global Error Handler ─────────────────────────
    @dp.error()
    async def global_error_handler(event: ErrorEvent) -> bool:
        """Barcha kutilmagan xatolarni tutib, log qilish."""
        logger.error(
            "Handler xatosi: %s\nUpdate: %s",
            event.exception,
            event.update,
            exc_info=event.exception,
        )
        # Foydalanuvchiga xato haqida xabar berish
        try:
            update = event.update
            if update.message:
                await update.message.answer("Xatolik yuz berdi. Keyinroq urinib ko'ring.")
            elif update.callback_query:
                await update.callback_query.answer(
                    "Xatolik yuz berdi.", show_alert=True
                )
        except Exception:
            pass  # Xato xabarini yuborishda ham xato bo'lsa, silent
        return True  # Xato handled deb belgilash

    # ── Lifecycle ────────────────────────────────────
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    logger.info("Bot ishga tushmoqda...")
    await dp.start_polling(
        bot,
        allowed_updates=dp.resolve_used_update_types(),
    )


if __name__ == "__main__":
    asyncio.run(main())
