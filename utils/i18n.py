"""
Tarjima tizimi (i18n).
JSON fayllardan tarjimalarni yuklaydi.
"""

import json
import logging
from pathlib import Path

import config

logger = logging.getLogger(__name__)

_translations: dict[str, dict[str, str]] = {}


def load_translations() -> None:
    """locales/ papkasidagi barcha tarjima fayllarini yuklash."""
    locales_dir = config.BASE_DIR / "locales"
    for lang_file in locales_dir.glob("*.json"):
        lang_code = lang_file.stem
        with open(lang_file, "r", encoding="utf-8") as f:
            _translations[lang_code] = json.load(f)
        logger.info("Tarjima yuklandi: %s", lang_code)


def t(key: str, lang: str = "uz_latin", **kwargs) -> str:
    """Tarjima qilingan matnni olish.

    Args:
        key: Tarjima kaliti (masalan: "welcome", "btn_order")
        lang: Til kodi (uz_latin / uz_cyrillic)
        **kwargs: Format argumentlari (masalan: name="Ali")

    Returns:
        Tarjima qilingan va formatlangan matn, yoki kalit topilmasa o'zi.
    """
    if lang not in _translations:
        lang = config.DEFAULT_LANGUAGE

    translations = _translations.get(lang, {})
    text = translations.get(key)

    if text is None:
        # Default tilga fallback
        text = _translations.get(config.DEFAULT_LANGUAGE, {}).get(key)

    if text is None:
        logger.warning("Tarjima topilmadi: %s [%s]", key, lang)
        return key

    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError as e:
            logger.warning("Tarjima format xatosi: %s [%s] - %s", key, lang, e)

    return text
