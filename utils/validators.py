"""
Validatsiya funksiyalari.
"""

import re
from html import escape as _html_escape


def escape_html(text: str) -> str:
    """HTML maxsus belgilarni xavfsiz qilish (<, >, & → &lt; &gt; &amp;)."""
    return _html_escape(text, quote=False)


def validate_phone(phone: str) -> str | None:
    """Telefon raqamni tekshirish va normalizatsiya qilish.

    Qabul qiladigan formatlar:
        +998901234567
        998901234567
        901234567  (9 raqam — +998 avtomatik qo'shiladi)
        8901234567 (eski format — 8 olib tashlanib +998 qo'shiladi)

    Returns:
        Normalizatsiya qilingan raqam (+998XXXXXXXXX) yoki None agar noto'g'ri.
    """
    # Bo'sh joy, tire, qavs, nuqta tozalash
    cleaned = re.sub(r"[\s\-\(\)\.\+]", "", phone.strip())

    # Faqat raqamlar qolishi kerak
    if not cleaned.isdigit() or len(cleaned) < 9:
        return None

    # 998XXXXXXXXX (12 raqam) — to'liq format
    if len(cleaned) == 12 and cleaned.startswith("998"):
        return f"+{cleaned}"

    # 9XXXXXXXX (9 raqam) — operator kodi bilan
    if len(cleaned) == 9 and cleaned[0] in "3456789":
        return f"+998{cleaned}"

    # 8XXXXXXXXX (10 raqam, eski format) — 8 ni olib tashlash
    if len(cleaned) == 10 and cleaned.startswith("8"):
        return f"+998{cleaned[1:]}"

    # 0XXXXXXXXX (10 raqam) — 0 ni olib tashlash
    if len(cleaned) == 10 and cleaned.startswith("0"):
        return f"+998{cleaned[1:]}"

    return None
