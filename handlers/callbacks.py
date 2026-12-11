"""
Menyu callback handlerlari.
Buyurtmalarim, Yordam, Til, Orqaga tugmalari.
"""

import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

import config
from utils.i18n import t
from utils.keyboards import main_menu_kb, language_kb, back_kb, DRIVER_PHONES_TEXT
from database.models.order import get_client_orders

logger = logging.getLogger(__name__)
router = Router(name="callbacks")


# ── ASOSIY MENYU ─────────────────────────────────────
@router.callback_query(F.data == "menu:main")
async def menu_main(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Asosiy menyuga qaytish."""
    await state.clear()
    is_admin = callback.from_user.id in config.BOT_ADMINS
    await callback.message.edit_text(
        t("welcome", lang),
        reply_markup=main_menu_kb(lang, is_admin=is_admin),
    )
    await callback.answer()


# ── HAYDOVCHI BILAN BOG'LANISH ────────────────────────
@router.callback_query(F.data == "menu:call_drivers")
async def call_drivers(callback: CallbackQuery, lang: str) -> None:
    """Haydovchi raqamlarini ko'rsatish."""
    await callback.message.edit_text(
        t("order_call_drivers", lang) + "\n\n" + DRIVER_PHONES_TEXT,
        reply_markup=back_kb("menu:main", lang),
    )
    await callback.answer()


# ── BUYURTMALARIM ────────────────────────────────────
@router.callback_query(F.data == "menu:my_orders")
async def my_orders(callback: CallbackQuery, lang: str) -> None:
    """Foydalanuvchining buyurtmalari."""
    orders = await get_client_orders(callback.from_user.id, limit=10)

    if not orders:
        await callback.message.edit_text(
            t("my_orders_empty", lang),
            reply_markup=back_kb("menu:main", lang),
        )
        await callback.answer()
        return

    text = t("my_orders_title", lang)
    for order in orders:
        # Status tarjimasi
        status_key = f"status_{order['status']}"
        status_text = t(status_key, lang)

        text += t(
            "my_order_item", lang,
            order_id=order["order_id"],
            route=order["route_name"],
            status=status_text,
        ) + "\n"

    await callback.message.edit_text(
        text,
        reply_markup=back_kb("menu:main", lang),
    )
    await callback.answer()


# ── YORDAM ───────────────────────────────────────────
@router.callback_query(F.data == "menu:help")
async def menu_help(callback: CallbackQuery, lang: str) -> None:
    """Yordam sahifasi."""
    await callback.message.edit_text(
        t("help_text", lang),
        reply_markup=back_kb("menu:main", lang),
    )
    await callback.answer()


# ── TIL O'ZGARTIRISH ────────────────────────────────
@router.callback_query(F.data == "menu:language")
async def menu_language(callback: CallbackQuery, lang: str) -> None:
    """Til tanlash sahifasi."""
    await callback.message.edit_text(
        t("choose_language", lang),
        reply_markup=language_kb(),
    )
    await callback.answer()
