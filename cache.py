"""
In-memory cache manager with TTL, LRU eviction, and thread-safe operations.
"""

import threading
import time
from collections import OrderedDict
from typing import Optional


class Cache:
    """
    Thread-safe key-value cache with per-key TTL and optional LRU eviction.
    Values are strings. Expired keys are removed lazily on access.
    When max_size is set, least-recently-used keys are evicted on full capacity.
    """

    def __init__(self, default_ttl: int = 300, max_size: Optional[int] = None) -> None:
        self._default_ttl = default_ttl
        self._max_size = max_size
        # OrderedDict: order = access order (first = LRU). key -> (value, expiry_timestamp)
        self._store: OrderedDict[str, tuple[str, float]] = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key: str) -> Optional[str]:
        """Return value if key exists and not expired, else None. Removes key if expired."""
        with self._lock:
            if key not in self._store:
                self._misses += 1
                return None
            value, expiry = self._store[key]
            if time.monotonic() > expiry:
                del self._store[key]
                self._misses += 1
                return None
            self._hits += 1
            # Move to end so this key is now "most recently used"
            self._store.move_to_end(key)
            return value

    def put(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        """Store value with optional TTL in seconds. Uses default_ttl if ttl is None."""
        ttl_sec = ttl if ttl is not None else self._default_ttl
        expiry = time.monotonic() + ttl_sec
        with self._lock:
            self._remove_expired()
            if key in self._store:
                self._store[key] = (value, expiry)
                self._store.move_to_end(key)
                return
            if self._max_size is not None and len(self._store) >= self._max_size:
                self._store.popitem(last=False)
                self._evictions += 1
            self._store[key] = (value, expiry)

    def delete(self, key: str) -> None:
        """Remove key if present. Idempotent (no error if key missing)."""
        with self._lock:
            self._store.pop(key, None)

    def get_stats(self) -> dict[str, int]:
        """Return current stats. Removes expired keys before counting."""
        with self._lock:
            self._remove_expired()
            return {
                "keys": len(self._store),
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
            }

    def _remove_expired(self) -> None:
        """Drop expired entries. Must be called with _lock held."""
        now = time.monotonic()
        expired = [k for k, (_, exp) in self._store.items() if now > exp]
        for k in expired:
            del self._store[k]
