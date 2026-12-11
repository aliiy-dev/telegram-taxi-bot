"""
Logging sozlamalari.
"""

import logging
import sys

from config import LOG_LEVEL


def setup_logging() -> None:
    """Logging ni sozlash."""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )

    # Uchinchi tomon kutubxonalar logini pasaytirish
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("asyncpg").setLevel(logging.WARNING)
