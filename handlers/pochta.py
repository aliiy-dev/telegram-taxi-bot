"""
Pochta (jo'natma) FSM handleri.
Flow: Yo'nalish → Izoh (nima, necha kg) → Telefon → Guruhga yuboriladi
"""

import logging

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config
from utils.i18n import t
from utils.keyboards import (
    pochta_route_selection_kb,
    main_menu_kb,
    driver_call_kb,
    DRIVER_PHONES_TEXT,
    REMOVE_KB,
)
from utils.validators import validate_phone
from utils.cache import route_cache
from database.models.route import get_active_routes, get_route
from database.models.order import count_today_orders
from services.order_service import process_new_pochta

# Kunlik buyurtma limiti
_DAILY_ORDER_LIMIT = 10

logger = logging.getLogger(__name__)
router = Router(name="pochta")


# ── FSM STATES ───────────────────────────────────────
class PochtaStates(StatesGroup):
    choosing_route = State()
    entering_description = State()
    entering_phone = State()


# ── CACHED ROUTES ────────────────────────────────────
async def _get_routes_cached() -> list[dict]:
    """Yo'nalishlarni cache dan olish."""
    cache_key = "active_routes"
    if cache_key in route_cache:
        return route_cache[cache_key]

    routes = await get_active_routes()
    route_cache[cache_key] = routes
    return routes


# ── 1. POCHTA BOSHLASH ──────────────────────────────
@router.callback_query(F.data == "menu:pochta")
async def start_pochta(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Pochta boshlash — yo'nalish tanlash."""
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
        t("pochta_choose_route", lang),
        reply_markup=pochta_route_selection_kb(routes, lang),
    )
    await state.set_state(PochtaStates.choosing_route)
    await callback.answer()


# ── 2. YO'NALISH TANLANDI → IZOH ────────────────────
@router.callback_query(PochtaStates.choosing_route, F.data.startswith("pochta_route:"))
async def pochta_route_selected(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Yo'nalish tanlandi, izoh so'rash."""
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
        t("pochta_enter_description", lang),
    )
    await state.set_state(PochtaStates.entering_description)
    await callback.answer()


# ── 3. IZOH KIRITILDI → TELEFON ─────────────────────
@router.message(PochtaStates.entering_description)
async def pochta_description_entered(
    message: Message, state: FSMContext, lang: str
) -> None:
    """Izoh kiritildi — telefon so'rash."""
    # Bekor qilish tekshirish
    if message.text and message.text.strip() == t("btn_cancel", lang):
        await state.clear()
        is_admin = message.from_user.id in config.BOT_ADMINS
        await message.answer(
            t("order_cancelled", lang),
            reply_markup=main_menu_kb(lang, is_admin=is_admin),
        )
        return

    description = (message.text or "").strip()
    if not description or len(description) < 3:
        await message.answer(t("pochta_description_too_short", lang))
        return

    if len(description) > 500:
        await message.answer(t("pochta_description_too_long", lang))
        return

    await state.update_data(description=description)

    await message.answer(
        t("order_enter_phone", lang),
    )
    await state.set_state(PochtaStates.entering_phone)


# ── 4. TELEFON KIRITILDI → BUYURTMA YARATISH ────────
@router.message(PochtaStates.entering_phone)
async def pochta_phone_entered(
    message: Message, state: FSMContext, lang: str, bot: Bot
) -> None:
    """Telefon raqam kiritildi — pochta buyurtma yaratish va guruhga yuborish."""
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

    # Kunlik limit tekshirish
    today_count = await count_today_orders(message.from_user.id)
    if today_count >= _DAILY_ORDER_LIMIT:
        await message.answer(t("order_daily_limit", lang))
        await state.clear()
        return

    # FSM ma'lumotlarini olish
    data = await state.get_data()
    await state.clear()

    client_name = message.from_user.full_name or message.from_user.first_name or ""

    # Pochta buyurtma yaratish va guruhga yuborish
    order = await process_new_pochta(
        bot=bot,
        client_user_id=message.from_user.id,
        route_id=data["route_id"],
        route_display=data["route_display"],
        client_name=client_name,
        client_phone=phone,
        description=data["description"],
        lang=lang,
        client_username=message.from_user.username,
    )

    # Klientga tasdiqlash
    await message.answer(
        t("pochta_created", lang,
          order_id=order["order_id"],
          route=data["route_display"]),
    )

    # Haydovchi raqamlari
    await message.answer(
        t("order_call_drivers", lang) + "\n\n" + DRIVER_PHONES_TEXT,
        reply_markup=driver_call_kb(lang),
    )
