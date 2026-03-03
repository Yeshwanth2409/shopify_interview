"""
Flask HTTP API for the in-memory cache manager.
Serves on localhost:8080.
"""

import os

from flask import Flask, jsonify, request

from cache import Cache

app = Flask(__name__)

# Config from env or defaults (unbounded, default_ttl=300)
DEFAULT_TTL = int(os.environ.get("CACHE_DEFAULT_TTL", "300"))
MAX_SIZE = os.environ.get("CACHE_MAX_SIZE")
cache = Cache(
    default_ttl=DEFAULT_TTL,
    max_size=int(MAX_SIZE) if MAX_SIZE is not None else None,
)


@app.route("/cache/stats", methods=["GET"])
def get_stats() -> tuple[dict, int]:
    """Return cache statistics: keys, hits, misses, evictions."""
    stats = cache.get_stats()
    return jsonify(stats), 200


@app.route("/cache/<key>", methods=["GET"])
def get_key(key: str) -> tuple[dict | str, int]:
    """Return value for key. 404 if missing or expired."""
    value = cache.get(key)
    if value is None:
        return jsonify({"error": "not found"}), 404
    return jsonify({"value": value}), 200


@app.route("/cache/<key>", methods=["PUT"])
def put_key(key: str) -> tuple[dict, int]:
    """Store value with optional ttl. Body: {"value": "...", "ttl": 60}."""
    data = request.get_json(silent=True)
    if not data or "value" not in data:
        return jsonify({"error": "missing 'value' in JSON body"}), 400
    value = data["value"]
    if not isinstance(value, str):
        return jsonify({"error": "value must be a string"}), 400
    ttl = data.get("ttl")
    if ttl is not None and (not isinstance(ttl, int) or ttl <= 0):
        return jsonify({"error": "ttl must be a positive integer"}), 400
    cache.put(key, value, ttl=ttl)
    return jsonify({"key": key, "value": value}), 200


@app.route("/cache/<key>", methods=["DELETE"])
def delete_key(key: str) -> tuple[str, int]:
    """Remove key. 204 No Content (idempotent)."""
    cache.delete(key)
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
