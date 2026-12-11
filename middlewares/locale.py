"""
Locale middleware.
Foydalanuvchi tilini data["lang"] ga o'rnatadi.
"""

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

import config


class LocaleMiddleware(BaseMiddleware):
    """Set data['lang'] from user's saved language."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        db_user = data.get("db_user")
        if db_user:
            data["lang"] = db_user.get("language", config.DEFAULT_LANGUAGE)
        else:
            data["lang"] = config.DEFAULT_LANGUAGE

        return await handler(event, data)
