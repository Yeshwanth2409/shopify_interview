"""Unit tests for Cache class."""

import time

import pytest

from cache import Cache


def test_put_get() -> None:
    """Happy path: put then get returns value."""
    c = Cache(default_ttl=300)
    c.put("k", "v")
    assert c.get("k") == "v"


def test_get_missing_returns_none() -> None:
    """Get on missing key returns None and counts miss."""
    c = Cache(default_ttl=300)
    assert c.get("missing") is None
    assert c.get_stats()["misses"] == 1


def test_overwrite() -> None:
    """Put overwrites existing key."""
    c = Cache(default_ttl=300)
    c.put("k", "v1")
    c.put("k", "v2")
    assert c.get("k") == "v2"


def test_delete_removes_key() -> None:
    """Delete removes key; get returns None."""
    c = Cache(default_ttl=300)
    c.put("k", "v")
    c.delete("k")
    assert c.get("k") is None


def test_delete_nonexistent_idempotent() -> None:
    """Delete on missing key does not raise."""
    c = Cache(default_ttl=300)
    c.delete("nonexistent")
    assert c.get_stats()["keys"] == 0


def test_expired_key_returns_none() -> None:
    """Get after TTL expires returns None and counts miss."""
    c = Cache(default_ttl=1)
    c.put("k", "v", ttl=1)
    assert c.get("k") == "v"
    time.sleep(1.1)
    assert c.get("k") is None
    assert c.get_stats()["misses"] >= 1


def test_hits_and_misses() -> None:
    """Hits and misses are counted correctly."""
    c = Cache(default_ttl=300)
    c.put("a", "1")
    c.get("a")
    c.get("a")
    c.get("missing")
    stats = c.get_stats()
    assert stats["hits"] == 2
    assert stats["misses"] == 1
    assert stats["keys"] == 1


def test_get_stats_keys_excludes_expired() -> None:
    """get_stats removes expired keys; key count is correct."""
    c = Cache(default_ttl=1)
    c.put("k", "v", ttl=1)
    time.sleep(1.1)
    stats = c.get_stats()
    assert stats["keys"] == 0


def test_lru_eviction() -> None:
    """When at max_size, put evicts LRU (oldest access)."""
    c = Cache(default_ttl=300, max_size=2)
    c.put("a", "1")
    c.put("b", "2")
    c.get("a")  # a is now MRU
    c.put("c", "3")  # b should be evicted (LRU)
    assert c.get("b") is None
    assert c.get("a") == "1"
    assert c.get("c") == "3"
    assert c.get_stats()["evictions"] == 1


def test_put_with_explicit_ttl() -> None:
    """Put with ttl uses that TTL, not default."""
    c = Cache(default_ttl=300)
    c.put("k", "v", ttl=1)
    assert c.get("k") == "v"
    time.sleep(1.1)
    assert c.get("k") is None
