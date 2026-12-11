"""
Sliding Window Rate Limiter.
Har user: max 2 req/sek, max 10 req/10sek.
Birinchi buzilishda ogohlantirish, keyin silent drop.
"""

import time
import logging
from collections import deque
from typing import Any, Awaitable, Callable, Union

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

from config import (
    BOT_ADMINS,
    RATE_LIMIT_PER_SEC,
    RATE_LIMIT_PER_10SEC,
    RATE_WARNING_COOLDOWN,
)

logger = logging.getLogger(__name__)


class ThrottleMiddleware(BaseMiddleware):
    """Sliding window rate limiter with warning-then-silent."""

    def __init__(self) -> None:
        self._history: dict[int, deque[float]] = {}
        self._warned: dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[Union[Message, CallbackQuery], dict[str, Any]], Awaitable[Any]],
        event: Union[Message, CallbackQuery],
        data: dict[str, Any],
    ) -> Any:
        if not hasattr(event, "from_user") or event.from_user is None:
            return await handler(event, data)

        user_id = event.from_user.id

        if user_id in BOT_ADMINS:
            return await handler(event, data)

        now = time.monotonic()

        if user_id not in self._history:
            self._history[user_id] = deque()

        history = self._history[user_id]

        while history and now - history[0] > 10.0:
            history.popleft()

        recent_1s = sum(1 for ts in history if now - ts < 1.0)
        recent_10s = len(history)

        if recent_1s >= RATE_LIMIT_PER_SEC or recent_10s >= RATE_LIMIT_PER_10SEC:
            last_warn = self._warned.get(user_id, 0.0)
            if now - last_warn > RATE_WARNING_COOLDOWN:
                self._warned[user_id] = now
                if isinstance(event, Message):
                    await event.answer("Sekinroq yuboring.")
            return

        history.append(now)

        if len(self._history) > 10_000:
            cutoff = now - 60
            stale = [
                uid for uid, h in self._history.items()
                if not h or h[-1] < cutoff
            ]
            for uid in stale:
                del self._history[uid]
                self._warned.pop(uid, None)

        return await handler(event, data)
