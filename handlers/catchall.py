"""
Catchall handler.
Noma'lum xabarlarni tutib olish.
"""

from aiogram import Router
from aiogram.types import Message

import config
from utils.i18n import t
from utils.keyboards import main_menu_kb

router = Router(name="catchall")


@router.message()
async def catchall(message: Message, lang: str = "uz_cyrillic") -> None:
    """Noma'lum xabarlarni tutish va menyuga yo'naltirish."""
    is_admin = message.from_user.id in config.BOT_ADMINS
    await message.answer(
        t("unknown_command", lang),
        reply_markup=main_menu_kb(lang, is_admin=is_admin),
    )
