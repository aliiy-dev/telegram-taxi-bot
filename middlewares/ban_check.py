"""
Ban check middleware.
Bloklangan foydalanuvchilarni to'xtatadi.
"""

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from utils.i18n import t

logger = logging.getLogger(__name__)


class BanCheckMiddleware(BaseMiddleware):
    """Block banned users from using the bot."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        db_user = data.get("db_user")
        if db_user and db_user.get("is_banned"):
            lang = db_user.get("language", "uz_latin")
            if isinstance(event, Message):
                await event.answer(t("user_banned", lang))
            elif isinstance(event, CallbackQuery):
                await event.answer(t("user_banned", lang), show_alert=True)
            return

        return await handler(event, data)
