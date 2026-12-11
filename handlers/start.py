"""
/start buyrug'i va til tanlash.
"""

import logging

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import config
from utils.i18n import t
from utils.keyboards import main_menu_kb, language_kb, REMOVE_KB
from database.models.user import update_language

logger = logging.getLogger(__name__)
router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, lang: str = "uz_cyrillic") -> None:
    """Botni ishga tushirish — to'g'ridan-to'g'ri menyu."""
    await state.clear()

    is_admin = message.from_user.id in config.BOT_ADMINS
    await message.answer(
        t("welcome", lang),
        reply_markup=main_menu_kb(lang, is_admin=is_admin),
    )


@router.callback_query(F.data.startswith("lang:"))
async def language_selected(callback: CallbackQuery, db_user: dict) -> None:
    """Til tanlash."""
    lang = callback.data.split(":")[1]

    # Whitelist tekshirish — faqat ruxsat etilgan tillar
    if lang not in ("uz_latin", "uz_cyrillic"):
        await callback.answer("Noto'g'ri til!", show_alert=True)
        return

    await update_language(callback.from_user.id, lang)

    await callback.message.edit_text(
        t("language_changed", lang),
    )

    # Asosiy menyuni ko'rsatish
    is_admin = callback.from_user.id in config.BOT_ADMINS
    await callback.message.answer(
        t("welcome", lang),
        reply_markup=main_menu_kb(lang, is_admin=is_admin),
    )
    await callback.answer()
