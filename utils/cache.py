"""
Cache yordamchi funksiyalari.
"""

from cachetools import TTLCache
from config import CACHE_MAX_SIZE, CACHE_TTL_ROUTES, CACHE_TTL_STATS

# Yo'nalishlar cache (1 soat)
route_cache: TTLCache = TTLCache(maxsize=CACHE_MAX_SIZE, ttl=CACHE_TTL_ROUTES)

# Statistika cache (5 daqiqa)
stats_cache: TTLCache = TTLCache(maxsize=100, ttl=CACHE_TTL_STATS)


def clear_route_cache() -> None:
    """Yo'nalishlar cache ni tozalash (yangi yo'nalish qo'shilganda)."""
    route_cache.clear()


def clear_stats_cache() -> None:
    """Statistika cache ni tozalash."""
    stats_cache.clear()
