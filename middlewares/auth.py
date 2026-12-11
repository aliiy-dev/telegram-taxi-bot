"""
Auto-register middleware.
Har bir xabarda foydalanuvchini yaratadi/yangilaydi va data["db_user"] ga o'rnatadi.
"""

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from database.models.user import upsert_user

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseMiddleware):
    """Auto-register users on every message/callback."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = None
        if isinstance(event, Message) and event.from_user:
            user = event.from_user
        elif isinstance(event, CallbackQuery) and event.from_user:
            user = event.from_user

        if user is None:
            return await handler(event, data)

        full_name = user.full_name or user.first_name or ""

        db_user = await upsert_user(
            user_id=user.id,
            username=user.username,
            full_name=full_name,
        )

        data["db_user"] = db_user
        return await handler(event, data)
