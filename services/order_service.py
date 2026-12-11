"""
Buyurtma xizmat logikasi.
Buyurtma xabarlarini formatlash va guruhga yuborish.
"""

import logging

from aiogram import Bot
from aiogram.enums import ParseMode

import config
from utils.i18n import t
from utils.validators import escape_html
from database.models.order import create_order, set_group_message_id

logger = logging.getLogger(__name__)


def _make_telegram_link(user_id: int, username: str | None, name: str) -> str:
    """Klient uchun Telegram link yaratish."""
    if username:
        return f"@{escape_html(username)}"
    return f'<a href="tg://user?id={user_id}">{escape_html(name)}</a>'


async def process_new_order(
    bot: Bot,
    client_user_id: int,
    route_id: int,
    route_display: str,
    client_name: str,
    client_phone: str,
    lang: str,
    client_username: str | None = None,
    travel_time: str = "",
    passenger_count: int = 1,
    client_gender: str | None = None,
    description: str | None = None,
) -> dict:
    """Yangi buyurtma yaratish va guruhga yuborish.

    Returns:
        Yaratilgan buyurtma dict.
    """
    # 1. DB ga yozish
    order = await create_order(
        client_user_id=client_user_id,
        route_id=route_id,
        client_name=client_name,
        client_phone=client_phone,
        travel_time=travel_time,
        passenger_count=passenger_count,
        client_gender=client_gender,
        description=description,
    )

    # 2. Guruh xabarini formatlash (HTML escape bilan)
    safe_name = escape_html(client_name)
    telegram_link = _make_telegram_link(client_user_id, client_username, client_name)
    group_text = t(
        "group_new_order", "uz_latin",
        order_id=order["order_id"],
        name=safe_name,
        phone=client_phone,
        route=route_display,
        telegram=telegram_link,
    )

    # Qo'shimcha ma'lumot bo'lsa qo'shish
    if description:
        group_text += f"\n\U0001f4dd Qo'shimcha: {escape_html(description)}"

    # 3. Guruhga yuborish
    if config.DRIVER_GROUP_ID:
        try:
            msg = await bot.send_message(
                chat_id=config.DRIVER_GROUP_ID,
                text=group_text,
                parse_mode=ParseMode.HTML,
            )
            # Guruh xabar ID ni saqlash
            await set_group_message_id(order["order_id"], msg.message_id)
        except Exception as e:
            logger.error("Guruhga xabar yuborishda xato: %s", e)

    return order


async def process_new_pochta(
    bot: Bot,
    client_user_id: int,
    route_id: int,
    route_display: str,
    client_name: str,
    client_phone: str,
    description: str,
    lang: str,
    client_username: str | None = None,
) -> dict:
    """Yangi pochta buyurtma yaratish va guruhga yuborish.

    Returns:
        Yaratilgan buyurtma dict.
    """
    # 1. DB ga yozish
    order = await create_order(
        client_user_id=client_user_id,
        route_id=route_id,
        client_name=client_name,
        client_phone=client_phone,
        travel_time="",
        passenger_count=0,
        order_type="pochta",
        description=description,
    )

    # 2. Guruh xabarini formatlash (HTML escape bilan)
    safe_name = escape_html(client_name)
    safe_desc = escape_html(description)
    telegram_link = _make_telegram_link(client_user_id, client_username, client_name)
    group_text = t(
        "group_new_pochta", "uz_latin",
        order_id=order["order_id"],
        name=safe_name,
        phone=client_phone,
        route=route_display,
        description=safe_desc,
        telegram=telegram_link,
    )

    # 3. Guruhga yuborish
    if config.DRIVER_GROUP_ID:
        try:
            msg = await bot.send_message(
                chat_id=config.DRIVER_GROUP_ID,
                text=group_text,
                parse_mode=ParseMode.HTML,
            )
            # Guruh xabar ID ni saqlash
            await set_group_message_id(order["order_id"], msg.message_id)
        except Exception as e:
            logger.error("Guruhga pochta xabar yuborishda xato: %s", e)

    return order
