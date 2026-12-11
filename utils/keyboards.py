"""
Barcha inline va reply klaviaturalar.
Chiroyli va sodda GUI.
"""

from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.i18n import t


# ── REPLY KEYBOARD REMOVE ────────────────────────────
REMOVE_KB = ReplyKeyboardRemove()


# ── TIL TANLASH ──────────────────────────────────────
def language_kb() -> InlineKeyboardMarkup:
    """Til tanlash klaviaturasi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="\U0001f1fa\U0001f1ff O'zbek (Lotin)",
            callback_data="lang:uz_latin",
        ),
        InlineKeyboardButton(
            text="\U0001f1fa\U0001f1ff \u040e\u0437\u0431\u0435\u043a (\u041a\u0438\u0440\u0438\u043b\u043b)",
            callback_data="lang:uz_cyrillic",
        ),
    )
    return builder.as_markup()


# ── ASOSIY MENYU ─────────────────────────────────────
def main_menu_kb(lang: str = "uz_latin", is_admin: bool = False) -> InlineKeyboardMarkup:
    """Asosiy menyu."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f695 {t('btn_order', lang)}",
            callback_data="menu:order",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f4e6 {t('btn_pochta', lang)}",
            callback_data="menu:pochta",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f4cb {t('btn_my_orders', lang)}",
            callback_data="menu:my_orders",
        ),
        InlineKeyboardButton(
            text=f"\u2753 {t('btn_help', lang)}",
            callback_data="menu:help",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f310 {t('btn_language', lang)}",
            callback_data="menu:language",
        ),
    )
    if is_admin:
        builder.row(
            InlineKeyboardButton(
                text=f"\u2699\ufe0f {t('btn_admin', lang)}",
                callback_data="admin:panel",
            ),
        )
    return builder.as_markup()


# ── ADMIN PANEL KLAVIATURALARI ──────────────────────
def admin_menu_kb(lang: str) -> InlineKeyboardMarkup:
    """Admin panel asosiy menyusi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f4ca {t('btn_admin_stats', lang)}",
            callback_data="admin:stats",
        ),
        InlineKeyboardButton(
            text=f"\U0001f465 {t('btn_admin_users', lang)}",
            callback_data="admin:users",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f5fa {t('btn_admin_routes', lang)}",
            callback_data="admin:routes",
        ),
        InlineKeyboardButton(
            text=f"\U0001f4cb {t('btn_admin_orders', lang)}",
            callback_data="admin:orders",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f697 {t('btn_admin_drivers', lang)}",
            callback_data="admin:drivers",
        ),
        InlineKeyboardButton(
            text=f"\U0001f4e2 {t('btn_admin_broadcast', lang)}",
            callback_data="admin:broadcast",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f6ab {t('btn_admin_ban', lang)}",
            callback_data="admin:ban",
        ),
        InlineKeyboardButton(
            text=f"\u2705 {t('btn_admin_unban', lang)}",
            callback_data="admin:unban",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u25c0\ufe0f {t('btn_back', lang)}",
            callback_data="menu:main",
        ),
    )
    return builder.as_markup()


def admin_back_kb(lang: str) -> InlineKeyboardMarkup:
    """Admin panelga qaytish tugmasi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\u25c0\ufe0f {t('btn_back', lang)}",
            callback_data="admin:panel",
        ),
    )
    return builder.as_markup()


def admin_orders_filter_kb(lang: str) -> InlineKeyboardMarkup:
    """Buyurtmalar filterlari."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="\U0001f4cb Barchasi", callback_data="admin:orders:all"),
        InlineKeyboardButton(text="\u23f3 Kutilmoqda", callback_data="admin:orders:pending"),
        InlineKeyboardButton(text="\u2705 Olingan", callback_data="admin:orders:claimed"),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u25c0\ufe0f {t('btn_back', lang)}",
            callback_data="admin:panel",
        ),
    )
    return builder.as_markup()


def admin_routes_action_kb(lang: str) -> InlineKeyboardMarkup:
    """Yo'nalishlar + qo'shish tugmasi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\u2795 {t('btn_admin_add_route', lang)}",
            callback_data="admin:route_add",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u25c0\ufe0f {t('btn_back', lang)}",
            callback_data="admin:panel",
        ),
    )
    return builder.as_markup()


# ── YO'NALISH TANLASH ────────────────────────────────
def route_selection_kb(routes: list[dict], lang: str) -> InlineKeyboardMarkup:
    """Yo'nalishlar ro'yxati."""
    builder = InlineKeyboardBuilder()
    for route in routes:
        builder.row(
            InlineKeyboardButton(
                text=f"\U0001f697 {route['origin']} \u2192 {route['destination']}",
                callback_data=f"route:{route['route_id']}",
            ),
        )
    builder.row(
        InlineKeyboardButton(
            text=f"\u274c {t('btn_cancel', lang)}",
            callback_data="cancel_order",
        ),
    )
    return builder.as_markup()


# ── POCHTA YO'NALISH TANLASH ────────────────────────
def pochta_route_selection_kb(routes: list[dict], lang: str) -> InlineKeyboardMarkup:
    """Pochta uchun yo'nalishlar ro'yxati."""
    builder = InlineKeyboardBuilder()
    for route in routes:
        builder.row(
            InlineKeyboardButton(
                text=f"\U0001f4e6 {route['origin']} \u2192 {route['destination']}",
                callback_data=f"pochta_route:{route['route_id']}",
            ),
        )
    builder.row(
        InlineKeyboardButton(
            text=f"\u274c {t('btn_cancel', lang)}",
            callback_data="cancel_order",
        ),
    )
    return builder.as_markup()


# ── VAQT TANLASH ─────────────────────────────────────
def time_selection_kb(lang: str) -> InlineKeyboardMarkup:
    """Vaqt tanlash."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\u23f0 {t('order_time_now', lang)}",
            callback_data="time:now",
        ),
        InlineKeyboardButton(
            text=f"\U0001f4c5 {t('order_time_today', lang)}",
            callback_data="time:today",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f305 {t('order_time_tomorrow', lang)}",
            callback_data="time:tomorrow",
        ),
        InlineKeyboardButton(
            text=f"\u270d\ufe0f {t('order_time_other', lang)}",
            callback_data="time:custom",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u274c {t('btn_cancel', lang)}",
            callback_data="cancel_order",
        ),
    )
    return builder.as_markup()


# ── YO'LOVCHILAR SONI ────────────────────────────────
def passengers_kb(lang: str) -> InlineKeyboardMarkup:
    """Yo'lovchilar soni."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="1\ufe0f\u20e3", callback_data="passengers:1"),
        InlineKeyboardButton(text="2\ufe0f\u20e3", callback_data="passengers:2"),
        InlineKeyboardButton(text="3\ufe0f\u20e3", callback_data="passengers:3"),
        InlineKeyboardButton(text="4\ufe0f\u20e3", callback_data="passengers:4"),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u274c {t('btn_cancel', lang)}",
            callback_data="cancel_order",
        ),
    )
    return builder.as_markup()


# ── JINS TANLASH ─────────────────────────────────────
def gender_kb(lang: str) -> InlineKeyboardMarkup:
    """Jins tanlash."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f468 {t('order_gender_male', lang)}",
            callback_data="gender:erkak",
        ),
        InlineKeyboardButton(
            text=f"\U0001f469 {t('order_gender_female', lang)}",
            callback_data="gender:ayol",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f46b {t('order_gender_mixed', lang)}",
            callback_data="gender:aralash",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u274c {t('btn_cancel', lang)}",
            callback_data="cancel_order",
        ),
    )
    return builder.as_markup()


# ── QO'SHIMCHA MA'LUMOT (buyurtmadan keyin) ─────────
def extra_info_kb(lang: str) -> InlineKeyboardMarkup:
    """Qo'shimcha ma'lumot qoldirish yoki o'tkazib yuborish."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f4dd {t('btn_extra_info', lang)}",
            callback_data="order:extra_info",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"\u23ed {t('btn_skip', lang)}",
            callback_data="order:skip_extra",
        ),
    )
    return builder.as_markup()


# ── HAYDOVCHI RAQAMLARI (buyurtmadan keyin ko'rsatiladi) ──
DRIVER_PHONES_TEXT = "\U0001f4de +998 XX XXX XX XX"


def driver_call_kb(lang: str) -> InlineKeyboardMarkup:
    """Menyuga qaytish tugmasi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\U0001f3e0 {t('btn_back', lang)} Menyu",
            callback_data="menu:main",
        ),
    )
    return builder.as_markup()


# ── ORQAGA TUGMASI ───────────────────────────────────
def back_kb(callback_data: str = "menu:main", lang: str = "uz_latin") -> InlineKeyboardMarkup:
    """Oddiy orqaga tugmasi."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=f"\u25c0\ufe0f {t('btn_back', lang)}",
            callback_data=callback_data,
        ),
    )
    return builder.as_markup()


# ── BEKOR QILISH (REPLY KEYBOARD) ────────────────────
def cancel_reply_kb(lang: str) -> ReplyKeyboardMarkup:
    """Bekor qilish reply klaviaturasi (FSM paytida)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=f"\u274c {t('btn_cancel', lang)}")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
