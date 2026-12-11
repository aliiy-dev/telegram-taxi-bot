"""
Admin buyruqlari va admin panel.
/stats, /addroute, /delroute, /routes, /ban, /unban, /broadcast, /drivers, /orders, /complete
+ Inline keyboard admin panel (callback handlerlar)
"""

import asyncio
import logging

from aiogram import Router, Bot, F
from aiogram.filters import Command, BaseFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ParseMode

import config
from utils.i18n import t
from utils.cache import clear_route_cache
from utils.keyboards import (
    admin_menu_kb, admin_back_kb, admin_orders_filter_kb,
    admin_routes_action_kb, main_menu_kb,
)
from database.models.user import (
    ban_user, unban_user, get_all_user_ids, get_user_count, get_user,
    get_recent_users,
)
from database.models.route import add_route, delete_route, get_all_routes
from database.models.order import get_recent_orders, complete_order
from database.models.driver import get_all_drivers, get_driver_count
from database.models.stats import (
    get_daily_stats, get_weekly_stats, get_monthly_stats,
    get_total_stats, get_top_driver,
)

logger = logging.getLogger(__name__)
router = Router(name="admin")


# ── ADMIN FILTER ─────────────────────────────────────
class IsAdmin(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in config.BOT_ADMINS


# ── ADMIN CALLBACK FILTER ────────────────────────────
class IsAdminCallback(BaseFilter):
    async def __call__(self, callback: CallbackQuery) -> bool:
        return callback.from_user.id in config.BOT_ADMINS


# ── FSM STATES ──────────────────────────────────────
class BroadcastStates(StatesGroup):
    waiting_for_message = State()


class AdminRouteStates(StatesGroup):
    waiting_for_route = State()


class AdminBanStates(StatesGroup):
    waiting_for_ban_id = State()


class AdminUnbanStates(StatesGroup):
    waiting_for_unban_id = State()


# ── /stats ───────────────────────────────────────────
@router.message(Command("stats"), IsAdmin())
async def cmd_stats(message: Message, lang: str) -> None:
    """Statistikani ko'rsatish."""
    daily = await get_daily_stats()
    weekly = await get_weekly_stats()
    monthly = await get_monthly_stats()
    total = await get_total_stats()
    users = await get_user_count()
    drivers = await get_driver_count()

    text = t(
        "admin_stats", lang,
        d_total=daily["total"], d_claimed=daily["claimed"],
        d_pending=daily["pending"], d_cancelled=daily["cancelled"],
        d_expired=daily["expired"],
        w_total=weekly["total"], w_claimed=weekly["claimed"],
        w_pending=weekly["pending"],
        m_total=monthly["total"], m_claimed=monthly["claimed"],
        users=users, drivers=drivers, t_total=total["total"],
    )

    # Eng faol haydovchi
    top = await get_top_driver(7)
    if top:
        name = f"@{top['username']}" if top.get("username") else top.get("full_name", "")
        text += t("admin_top_driver", lang, name=name, count=top["claim_count"])

    await message.answer(text)


# ── /addroute ────────────────────────────────────────
@router.message(Command("addroute"), IsAdmin())
async def cmd_addroute(message: Message, lang: str) -> None:
    """Yangi yo'nalish qo'shish. Format: /addroute Andijon Toshkent"""
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer(t("admin_usage_addroute", lang))
        return

    _, origin, destination = parts
    origin = origin.strip().capitalize()
    destination = destination.strip().capitalize()

    route = await add_route(origin, destination)
    if route:
        clear_route_cache()
        await message.answer(
            t("admin_route_added", lang, route=route["display_name"])
        )
    else:
        await message.answer(t("admin_route_exists", lang))


# ── /delroute ────────────────────────────────────────
@router.message(Command("delroute"), IsAdmin())
async def cmd_delroute(message: Message, lang: str) -> None:
    """Yo'nalishni o'chirish. Format: /delroute 1"""
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer(t("admin_usage_delroute", lang))
        return

    route_id = int(parts[1])
    success = await delete_route(route_id)
    if success:
        clear_route_cache()
        await message.answer(t("admin_route_deleted", lang, route_id=route_id))
    else:
        await message.answer(t("admin_route_not_found", lang))


# ── /routes ──────────────────────────────────────────
@router.message(Command("routes"), IsAdmin())
async def cmd_routes(message: Message, lang: str) -> None:
    """Barcha yo'nalishlar ro'yxati."""
    routes = await get_all_routes()
    if not routes:
        await message.answer(t("admin_route_not_found", lang))
        return

    text = t("admin_routes_title", lang)
    for route in routes:
        emoji = "\u2705" if route["is_active"] else "\u274c"
        status = "Faol" if route["is_active"] else "O'chirilgan"
        text += t(
            "admin_route_item", lang,
            emoji=emoji,
            route_id=route["route_id"],
            display_name=route["display_name"],
            status=status,
        ) + "\n"

    await message.answer(text)


# ── /ban ─────────────────────────────────────────────
@router.message(Command("ban"), IsAdmin())
async def cmd_ban(message: Message, lang: str) -> None:
    """Foydalanuvchini bloklash. Format: /ban 123456789"""
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer(t("admin_usage_ban", lang))
        return

    user_id = int(parts[1])
    user = await get_user(user_id)
    if not user:
        await message.answer(t("admin_user_not_found", lang))
        return

    success = await ban_user(user_id)
    if success:
        await message.answer(t("admin_user_banned", lang, user_id=user_id))
    else:
        await message.answer(t("admin_ban_failed", lang))


# ── /unban ───────────────────────────────────────────
@router.message(Command("unban"), IsAdmin())
async def cmd_unban(message: Message, lang: str) -> None:
    """Foydalanuvchini blokdan chiqarish. Format: /unban 123456789"""
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer(t("admin_usage_unban", lang))
        return

    user_id = int(parts[1])
    success = await unban_user(user_id)
    if success:
        await message.answer(t("admin_user_unbanned", lang, user_id=user_id))
    else:
        await message.answer(t("admin_unban_failed", lang))


# ── /broadcast ───────────────────────────────────────
@router.message(Command("broadcast"), IsAdmin())
async def cmd_broadcast(message: Message, state: FSMContext, lang: str) -> None:
    """Broadcast boshlash."""
    await state.set_state(BroadcastStates.waiting_for_message)
    await message.answer(t("admin_broadcast_prompt", lang))


@router.message(BroadcastStates.waiting_for_message, IsAdmin())
async def process_broadcast(message: Message, state: FSMContext, bot: Bot, lang: str) -> None:
    """Broadcast xabarini yuborish."""
    # /cancel bilan bekor qilish imkoniyati
    if message.text and message.text.strip().startswith("/cancel"):
        await state.clear()
        await message.answer(t("order_cancelled", lang))
        return

    await state.clear()

    user_ids = await get_all_user_ids()
    await message.answer(
        t("admin_broadcast_started", lang, count=len(user_ids))
    )

    success = 0
    fail = 0

    for i, uid in enumerate(user_ids):
        try:
            await message.copy_to(uid)
            success += 1
        except Exception:
            fail += 1

        # Telegram limitlariga rioya qilish
        if (i + 1) % 25 == 0:
            await asyncio.sleep(1)

    await message.answer(
        t("admin_broadcast_done", lang, success=success, fail=fail)
    )


# ── /drivers ─────────────────────────────────────────
@router.message(Command("drivers"), IsAdmin())
async def cmd_drivers(message: Message, lang: str) -> None:
    """Haydovchilar ro'yxati."""
    drivers = await get_all_drivers()
    if not drivers:
        await message.answer(t("admin_no_drivers", lang))
        return

    text = t("admin_drivers_title", lang)
    for i, d in enumerate(drivers, 1):
        text += t(
            "admin_driver_item", lang,
            num=i,
            name=d.get("full_name", ""),
            username=d.get("username", "-"),
            claimed=d.get("total_claimed", 0),
        ) + "\n"

    await message.answer(text)


# ── /orders ──────────────────────────────────────────
@router.message(Command("orders"), IsAdmin())
async def cmd_orders(message: Message, lang: str) -> None:
    """Buyurtmalar ro'yxati. Format: /orders [pending|claimed|all]"""
    parts = message.text.split()
    status_filter = parts[1] if len(parts) > 1 else None

    if status_filter == "all":
        status_filter = None

    orders = await get_recent_orders(status=status_filter, limit=20)
    if not orders:
        await message.answer(t("admin_no_orders", lang))
        return

    filter_name = status_filter or "barcha"
    text = t("admin_orders_title", lang, filter=filter_name)

    for order in orders:
        status_key = f"status_{order['status']}"
        status_text = t(status_key, lang)
        text += (
            f"#{order['order_id']} | {order['route_name']} | "
            f"{order['client_full_name']} | {order['travel_time']} | "
            f"{status_text}\n"
        )

    await message.answer(text)


# ── /complete ────────────────────────────────────────
@router.message(Command("complete"), IsAdmin())
async def cmd_complete(message: Message, lang: str) -> None:
    """Buyurtmani tugatish. Format: /complete 1234"""
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer(t("admin_usage_complete", lang))
        return

    order_id = int(parts[1])
    success = await complete_order(order_id, message.from_user.id)
    if success:
        await message.answer(
            t("admin_order_completed", lang, order_id=order_id)
        )
    else:
        await message.answer(t("admin_order_complete_fail", lang))


# ── /cancel (admin FSM) ─────────────────────────────
@router.message(Command("cancel"), IsAdmin())
async def cmd_cancel(message: Message, state: FSMContext, lang: str) -> None:
    """Admin FSM ni bekor qilish."""
    current = await state.get_state()
    if current:
        await state.clear()
        await message.answer(t("order_cancelled", lang))
    else:
        await message.answer("Bekor qilinadigan amal yo'q.")


# ═══════════════════════════════════════════════════════
# ══ ADMIN PANEL (INLINE KEYBOARD CALLBACKS) ═══════════
# ═══════════════════════════════════════════════════════


# ── ADMIN PANEL MENYU ────────────────────────────────
@router.callback_query(F.data == "admin:panel", IsAdminCallback())
async def admin_panel(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Admin panel asosiy menyusi."""
    await state.clear()
    await callback.message.edit_text(
        t("admin_panel_title", lang),
        reply_markup=admin_menu_kb(lang),
    )
    await callback.answer()


# ── STATISTIKA ───────────────────────────────────────
@router.callback_query(F.data == "admin:stats", IsAdminCallback())
async def admin_stats_cb(callback: CallbackQuery, lang: str) -> None:
    """Statistikani ko'rsatish (callback versiya)."""
    daily = await get_daily_stats()
    weekly = await get_weekly_stats()
    monthly = await get_monthly_stats()
    total = await get_total_stats()
    users = await get_user_count()
    drivers = await get_driver_count()

    text = t(
        "admin_stats", lang,
        d_total=daily["total"], d_claimed=daily["claimed"],
        d_pending=daily["pending"], d_cancelled=daily["cancelled"],
        d_expired=daily["expired"],
        w_total=weekly["total"], w_claimed=weekly["claimed"],
        w_pending=weekly["pending"],
        m_total=monthly["total"], m_claimed=monthly["claimed"],
        users=users, drivers=drivers, t_total=total["total"],
    )

    # Eng faol haydovchi
    top = await get_top_driver(7)
    if top:
        name = f"@{top['username']}" if top.get("username") else top.get("full_name", "")
        text += t("admin_top_driver", lang, name=name, count=top["claim_count"])

    # Oxirgi 10 ta foydalanuvchi
    recent = await get_recent_users(10)
    if recent:
        text += t("admin_recent_users", lang)
        for u in recent:
            uname = f" (@{u['username']})" if u.get("username") else ""
            text += f"  <code>{u['user_id']}</code>{uname}\n"

    await callback.message.edit_text(
        text,
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ── FOYDALANUVCHILAR ─────────────────────────────────
@router.callback_query(F.data == "admin:users", IsAdminCallback())
async def admin_users_cb(callback: CallbackQuery, lang: str) -> None:
    """Foydalanuvchilar soni va oxirgi 10 tasi."""
    users_count = await get_user_count()
    recent = await get_recent_users(10)

    text = f"\U0001f465 <b>Foydalanuvchilar: {users_count} ta</b>\n"
    text += t("admin_recent_users", lang)
    for u in recent:
        uname = f" (@{u['username']})" if u.get("username") else ""
        fname = f" — {u['full_name']}" if u.get("full_name") else ""
        text += f"  <code>{u['user_id']}</code>{uname}{fname}\n"

    await callback.message.edit_text(
        text,
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ── YO'NALISHLAR ────────────────────────────────────
@router.callback_query(F.data == "admin:routes", IsAdminCallback())
async def admin_routes_cb(callback: CallbackQuery, lang: str) -> None:
    """Yo'nalishlar ro'yxati."""
    routes = await get_all_routes()

    if not routes:
        text = t("admin_route_not_found", lang)
    else:
        text = t("admin_routes_title", lang)
        for route in routes:
            emoji = "\u2705" if route["is_active"] else "\u274c"
            status = "Faol" if route["is_active"] else "O'chirilgan"
            text += t(
                "admin_route_item", lang,
                emoji=emoji,
                route_id=route["route_id"],
                display_name=route["display_name"],
                status=status,
            ) + "\n"

    await callback.message.edit_text(
        text,
        reply_markup=admin_routes_action_kb(lang),
    )
    await callback.answer()


# ── YO'NALISH QO'SHISH (FSM) ────────────────────────
@router.callback_query(F.data == "admin:route_add", IsAdminCallback())
async def admin_route_add_cb(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Yo'nalish qo'shish boshlash."""
    await state.set_state(AdminRouteStates.waiting_for_route)
    await callback.message.edit_text(
        t("admin_enter_route", lang),
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


@router.message(AdminRouteStates.waiting_for_route, IsAdmin())
async def admin_route_add_process(message: Message, state: FSMContext, lang: str) -> None:
    """Yo'nalish qo'shish — matn kiritildi."""
    await state.clear()

    if not message.text:
        await message.answer(t("admin_usage_addroute", lang))
        return

    parts = message.text.strip().split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(t("admin_usage_addroute", lang))
        return

    origin = parts[0].strip().capitalize()
    destination = parts[1].strip().capitalize()

    route = await add_route(origin, destination)
    if route:
        clear_route_cache()
        await message.answer(
            t("admin_route_added", lang, route=route["display_name"])
        )
    else:
        await message.answer(t("admin_route_exists", lang))


# ── BUYURTMALAR ─────────────────────────────────────
@router.callback_query(F.data == "admin:orders", IsAdminCallback())
async def admin_orders_cb(callback: CallbackQuery, lang: str) -> None:
    """Buyurtmalar — filter tanlash."""
    await callback.message.edit_text(
        t("admin_orders_title", lang, filter="tanlang"),
        reply_markup=admin_orders_filter_kb(lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:orders:"), IsAdminCallback())
async def admin_orders_filter_cb(callback: CallbackQuery, lang: str) -> None:
    """Buyurtmalar — filterga qarab ko'rsatish."""
    filter_type = callback.data.split(":")[-1]
    status_filter = None if filter_type == "all" else filter_type

    orders = await get_recent_orders(status=status_filter, limit=20)
    if not orders:
        await callback.message.edit_text(
            t("admin_no_orders", lang),
            reply_markup=admin_back_kb(lang),
        )
        await callback.answer()
        return

    filter_name = filter_type if filter_type != "all" else "barcha"
    text = t("admin_orders_title", lang, filter=filter_name)

    for order in orders:
        status_key = f"status_{order['status']}"
        status_text = t(status_key, lang)
        text += (
            f"#{order['order_id']} | {order['route_name']} | "
            f"{order['client_full_name']} | {status_text}\n"
        )

    await callback.message.edit_text(
        text,
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ── HAYDOVCHILAR ────────────────────────────────────
@router.callback_query(F.data == "admin:drivers", IsAdminCallback())
async def admin_drivers_cb(callback: CallbackQuery, lang: str) -> None:
    """Haydovchilar ro'yxati."""
    drivers = await get_all_drivers()

    if not drivers:
        await callback.message.edit_text(
            t("admin_no_drivers", lang),
            reply_markup=admin_back_kb(lang),
        )
        await callback.answer()
        return

    text = t("admin_drivers_title", lang)
    for i, d in enumerate(drivers, 1):
        text += t(
            "admin_driver_item", lang,
            num=i,
            name=d.get("full_name", ""),
            username=d.get("username", "-"),
            claimed=d.get("total_claimed", 0),
        ) + "\n"

    await callback.message.edit_text(
        text,
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ── BROADCAST (CALLBACK) ────────────────────────────
@router.callback_query(F.data == "admin:broadcast", IsAdminCallback())
async def admin_broadcast_cb(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Broadcast boshlash (callback versiya)."""
    await state.set_state(BroadcastStates.waiting_for_message)
    await callback.message.edit_text(
        t("admin_broadcast_prompt", lang),
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ── BAN (CALLBACK + FSM) ────────────────────────────
@router.callback_query(F.data == "admin:ban", IsAdminCallback())
async def admin_ban_cb(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Ban — user ID so'rash."""
    await state.set_state(AdminBanStates.waiting_for_ban_id)
    await callback.message.edit_text(
        t("admin_enter_ban_id", lang),
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


@router.message(AdminBanStates.waiting_for_ban_id, IsAdmin())
async def admin_ban_process(message: Message, state: FSMContext, lang: str) -> None:
    """Ban — user ID kiritildi."""
    await state.clear()

    if not message.text:
        await message.answer(t("admin_usage_ban", lang))
        return

    text = message.text.strip()
    if not text.isdigit():
        await message.answer(t("admin_usage_ban", lang))
        return

    user_id = int(text)
    user = await get_user(user_id)
    if not user:
        await message.answer(t("admin_user_not_found", lang))
        return

    success = await ban_user(user_id)
    if success:
        await message.answer(t("admin_user_banned", lang, user_id=user_id))
    else:
        await message.answer(t("admin_ban_failed", lang))


# ── UNBAN (CALLBACK + FSM) ──────────────────────────
@router.callback_query(F.data == "admin:unban", IsAdminCallback())
async def admin_unban_cb(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Unban — user ID so'rash."""
    await state.set_state(AdminUnbanStates.waiting_for_unban_id)
    await callback.message.edit_text(
        t("admin_enter_unban_id", lang),
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


@router.message(AdminUnbanStates.waiting_for_unban_id, IsAdmin())
async def admin_unban_process(message: Message, state: FSMContext, lang: str) -> None:
    """Unban — user ID kiritildi."""
    await state.clear()

    if not message.text:
        await message.answer(t("admin_usage_unban", lang))
        return

    text = message.text.strip()
    if not text.isdigit():
        await message.answer(t("admin_usage_unban", lang))
        return

    user_id = int(text)
    success = await unban_user(user_id)
    if success:
        await message.answer(t("admin_user_unbanned", lang, user_id=user_id))
    else:
        await message.answer(t("admin_unban_failed", lang))
