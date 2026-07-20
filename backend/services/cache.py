"""TTL-кеш для тяжёлых запросов. 60 сек по умолчанию."""
import time
from functools import wraps
from typing import Callable

_cache: dict[str, tuple[float, object]] = {}
_DEFAULT_TTL = 60
MAX_CACHE_SIZE = 1000


def cached(ttl: int = _DEFAULT_TTL) -> Callable:
    """Декоратор: кеширует результат функции на ttl секунд."""
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__module__}.{fn.__name__}:{args}:{kwargs}"
            now = time.time()
            if key in _cache:
                ts, val = _cache[key]
                if now - ts < ttl:
                    return val
            result = fn(*args, **kwargs)
            if len(_cache) >= MAX_CACHE_SIZE:
                _cache.pop(next(iter(_cache)))
            _cache[key] = (now, result)
            return result
        wrapper.invalidate = lambda *a, **kw: _cache.pop(
            f"{fn.__module__}.{fn.__name__}:{a}:{kw}", None
        )
        return wrapper
    return decorator


def clear_cache():
    """Очистить весь кеш."""
    _cache.clear()
