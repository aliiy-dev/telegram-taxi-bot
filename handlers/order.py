"""
Buyurtma FSM handleri.
Flow: Yo'nalish → Telefon → Guruhga yuboriladi
"""

import logging

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config
from utils.i18n import t
from utils.keyboards import (
    route_selection_kb,
    main_menu_kb,
    driver_call_kb,
    extra_info_kb,
    DRIVER_PHONES_TEXT,
    REMOVE_KB,
)
from utils.validators import validate_phone
from utils.cache import route_cache
from database.models.route import get_active_routes, get_route
from database.models.order import count_today_orders
from services.order_service import process_new_order

# Kunlik buyurtma limiti
_DAILY_ORDER_LIMIT = 10

logger = logging.getLogger(__name__)
router = Router(name="order")


# ── FSM STATES ───────────────────────────────────────
class OrderStates(StatesGroup):
    choosing_route = State()
    entering_phone = State()
    entering_extra_info = State()


# ── CACHED ROUTES ────────────────────────────────────
async def _get_routes_cached() -> list[dict]:
    """Yo'nalishlarni cache dan olish."""
    cache_key = "active_routes"
    if cache_key in route_cache:
        return route_cache[cache_key]

    routes = await get_active_routes()
    route_cache[cache_key] = routes
    return routes


# ── 1. BUYURTMA BOSHLASH ─────────────────────────────
@router.callback_query(F.data == "menu:order")
async def start_order(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Buyurtma boshlash — yo'nalish tanlash."""
    await state.clear()

    routes = await _get_routes_cached()
    if not routes:
        is_admin = callback.from_user.id in config.BOT_ADMINS
        await callback.message.edit_text(
            t("order_no_routes", lang),
            reply_markup=main_menu_kb(lang, is_admin=is_admin),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        t("order_choose_route", lang),
        reply_markup=route_selection_kb(routes, lang),
    )
    await state.set_state(OrderStates.choosing_route)
    await callback.answer()


# ── 2. YO'NALISH TANLANDI → TELEFON ──────────────────
@router.callback_query(OrderStates.choosing_route, F.data.startswith("route:"))
async def route_selected(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Yo'nalish tanlandi, telefon so'rash."""
    try:
        route_id = int(callback.data.split(":")[1])
    except (ValueError, IndexError):
        await callback.answer("Noto'g'ri ma'lumot", show_alert=True)
        return

    route = await get_route(route_id)

    if not route:
        await callback.answer("Yo'nalish topilmadi", show_alert=True)
        return

    await state.update_data(
        route_id=route_id,
        route_display=route["display_name"],
    )

    await callback.message.edit_text(
        t("order_enter_phone", lang),
    )
    await state.set_state(OrderStates.entering_phone)
    await callback.answer()


# ── 3. TELEFON KIRITILDI → BUYURTMA YARATISH ──────────
@router.message(OrderStates.entering_phone)
async def phone_entered(
    message: Message, state: FSMContext, lang: str, bot: Bot
) -> None:
    """Telefon raqam kiritildi — buyurtma yaratish va guruhga yuborish."""
    # Bekor qilish tekshirish
    if message.text and message.text.strip() == t("btn_cancel", lang):
        await state.clear()
        is_admin = message.from_user.id in config.BOT_ADMINS
        await message.answer(
            t("order_cancelled", lang),
            reply_markup=main_menu_kb(lang, is_admin=is_admin),
        )
        return

    phone = validate_phone(message.text or "")
    if not phone:
        await message.answer(t("order_invalid_phone", lang))
        return

    # Telefonni saqlash va qo'shimcha ma'lumot so'rash
    await state.update_data(client_phone=phone)
    await message.answer(
        t("order_extra_info_prompt", lang),
        reply_markup=extra_info_kb(lang),
    )
    await state.set_state(OrderStates.entering_extra_info)


# ── 4a. QO'SHIMCHA MA'LUMOT O'TKAZIB YUBORISH ────────
@router.callback_query(OrderStates.entering_extra_info, F.data == "order:skip_extra")
async def skip_extra_info(callback: CallbackQuery, state: FSMContext, lang: str, bot: Bot) -> None:
    """Qo'shimcha ma'lumot o'tkazib yuborish — buyurtma yaratish."""
    # Kunlik limit tekshirish
    today_count = await count_today_orders(callback.from_user.id)
    if today_count >= _DAILY_ORDER_LIMIT:
        await callback.message.edit_text(t("order_daily_limit", lang))
        await callback.answer()
        await state.clear()
        return

    data = await state.get_data()
    await state.clear()

    client_name = callback.from_user.full_name or callback.from_user.first_name or ""

    order = await process_new_order(
        bot=bot,
        client_user_id=callback.from_user.id,
        route_id=data["route_id"],
        route_display=data["route_display"],
        client_name=client_name,
        client_phone=data["client_phone"],
        lang=lang,
        client_username=callback.from_user.username,
    )

    await callback.message.edit_text(
        t("order_created", lang,
          order_id=order["order_id"],
          route=data["route_display"]),
    )
    await callback.message.answer(
        t("order_call_drivers", lang) + "\n\n" + DRIVER_PHONES_TEXT,
        reply_markup=driver_call_kb(lang),
    )
    await callback.answer()


# ── 4b. QO'SHIMCHA MA'LUMOT KIRITISH BOSHLASH ────────
@router.callback_query(OrderStates.entering_extra_info, F.data == "order:extra_info")
async def start_extra_info(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Qo'shimcha ma'lumot kiritish boshlash."""
    await callback.message.edit_text(
        t("order_enter_extra_info", lang),
    )
    await callback.answer()


# ── 4c. QO'SHIMCHA MA'LUMOT KIRITILDI → BUYURTMA ─────
@router.message(OrderStates.entering_extra_info)
async def extra_info_entered(
    message: Message, state: FSMContext, lang: str, bot: Bot
) -> None:
    """Qo'shimcha ma'lumot kiritildi — buyurtma yaratish."""
    # Bekor qilish tekshirish
    if message.text and message.text.strip() == t("btn_cancel", lang):
        await state.clear()
        is_admin = message.from_user.id in config.BOT_ADMINS
        await message.answer(
            t("order_cancelled", lang),
            reply_markup=main_menu_kb(lang, is_admin=is_admin),
        )
        return

    extra_text = (message.text or "").strip()
    if not extra_text:
        await message.answer(t("order_enter_extra_info", lang))
        return

    # Uzunlik limiti — 500 belgi
    if len(extra_text) > 500:
        await message.answer(t("pochta_description_too_long", lang))
        return

    # Kunlik limit tekshirish
    today_count = await count_today_orders(message.from_user.id)
    if today_count >= _DAILY_ORDER_LIMIT:
        await message.answer(t("order_daily_limit", lang))
        await state.clear()
        return

    data = await state.get_data()
    await state.clear()

    client_name = message.from_user.full_name or message.from_user.first_name or ""

    order = await process_new_order(
        bot=bot,
        client_user_id=message.from_user.id,
        route_id=data["route_id"],
        route_display=data["route_display"],
        client_name=client_name,
        client_phone=data["client_phone"],
        lang=lang,
        client_username=message.from_user.username,
        description=extra_text,
    )

    await message.answer(
        t("order_created", lang,
          order_id=order["order_id"],
          route=data["route_display"]),
    )
    await message.answer(
        t("order_call_drivers", lang) + "\n\n" + DRIVER_PHONES_TEXT,
        reply_markup=driver_call_kb(lang),
    )


# ── BEKOR QILISH ─────────────────────────────────────
@router.callback_query(F.data == "cancel_order")
async def cancel_order(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Buyurtmani bekor qilish (FSM ni tozalash)."""
    await state.clear()
    await callback.message.edit_text(
        t("order_cancelled", lang),
    )
    is_admin = callback.from_user.id in config.BOT_ADMINS
    await callback.message.answer(
        t("welcome", lang),
        reply_markup=main_menu_kb(lang, is_admin=is_admin),
    )
    await callback.answer()
