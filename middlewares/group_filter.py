"""
Group filter middleware.
Faqat private chat xabarlarini o'tkazadi.
Guruh xabarlarini silent drop qiladi (bot faqat guruhga yozadi, o'qimaydi).
"""

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message

import config


class GroupFilterMiddleware(BaseMiddleware):
    """Only allow private chat messages. Drop group messages silently."""

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        # Faqat private chat xabarlarini o'tkazish
        if event.chat.type == "private":
            return await handler(event, data)

        # Guruh xabarlarini silent drop
        return
