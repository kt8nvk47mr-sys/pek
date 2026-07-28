"""Tests for cache module: TTL, eviction, hit/miss."""
import time
from unittest.mock import patch

import pytest

from backend.services.cache import MAX_CACHE_SIZE, _cache, cached, clear_cache


@pytest.fixture(autouse=True)
def clean_cache():
    """Clear cache before and after each test."""
    _cache.clear()
    yield
    _cache.clear()


class TestCachedDecorator:
    """TTL-based caching behavior."""

    def test_cache_hit_returns_cached_value(self):
        """Second call with same args returns cached result without calling fn."""
        call_count = 0

        @cached(ttl=60)
        def expensive(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        result1 = expensive(5)
        result2 = expensive(5)

        assert result1 == 10
        assert result2 == 10
        assert call_count == 1

    def test_cache_miss_different_args(self):
        """Different args trigger separate cache entries."""
        call_count = 0

        @cached(ttl=60)
        def expensive(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        expensive(1)
        expensive(2)

        assert call_count == 2

    def test_ttl_expiry(self):
        """After TTL expires, function is called again."""
        call_count = 0

        @cached(ttl=1)
        def expensive(x):
            nonlocal call_count
            call_count += 1
            return x

        expensive(42)
        assert call_count == 1

        time.sleep(1.1)
        expensive(42)
        assert call_count == 2

    def test_max_size_eviction(self):
        """When cache reaches MAX_CACHE_SIZE, oldest entry is evicted."""
        @cached(ttl=60)
        def expensive(x):
            return x

        for i in range(MAX_CACHE_SIZE + 1):
            expensive(i)

        assert len(_cache) == MAX_CACHE_SIZE

    def test_invalidate_removes_entry(self):
        """invalidate() removes a specific cached entry."""
        call_count = 0

        @cached(ttl=60)
        def expensive(x):
            nonlocal call_count
            call_count += 1
            return x

        expensive(5)
        assert call_count == 1

        expensive.invalidate(5)
        expensive(5)
        assert call_count == 2

    def test_invalidate_nonexistent_is_noop(self):
        """invalidate() on missing key does not raise."""
        @cached(ttl=60)
        def expensive(x):
            return x

        expensive.invalidate(999)  # should not raise


class TestClearCache:
    """clear_cache empties the entire store."""

    def test_clear_removes_all(self):
        @cached(ttl=60)
        def expensive(x):
            return x

        expensive(1)
        expensive(2)
        assert len(_cache) == 2

        clear_cache()
        assert len(_cache) == 0

    def test_clear_on_empty_cache(self):
        """clear_cache on empty store is a no-op."""
        clear_cache()
        assert len(_cache) == 0
