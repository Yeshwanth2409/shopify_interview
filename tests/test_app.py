"""API tests for Flask cache endpoints."""

import pytest
from flask.testing import FlaskClient

from app import app


@pytest.fixture
def client() -> FlaskClient:
    return app.test_client()


def test_put_then_get(client: FlaskClient) -> None:
    """PUT then GET returns 200 and value."""
    r = client.put("/cache/hello", json={"value": "world"})
    assert r.status_code == 200
    r = client.get("/cache/hello")
    assert r.status_code == 200
    assert r.get_json() == {"value": "world"}


def test_get_missing_returns_404(client: FlaskClient) -> None:
    """GET missing key returns 404."""
    r = client.get("/cache/nonexistent")
    assert r.status_code == 404
    assert r.get_json()["error"] == "not found"


def test_delete_returns_204(client: FlaskClient) -> None:
    """DELETE returns 204 No Content."""
    client.put("/cache/foo", json={"value": "bar"})
    r = client.delete("/cache/foo")
    assert r.status_code == 204
    assert r.data == b""


def test_delete_nonexistent_204(client: FlaskClient) -> None:
    """DELETE on missing key still returns 204 (idempotent)."""
    r = client.delete("/cache/nothere")
    assert r.status_code == 204


def test_get_stats(client: FlaskClient) -> None:
    """GET /cache/stats returns keys, hits, misses, evictions."""
    r = client.get("/cache/stats")
    assert r.status_code == 200
    data = r.get_json()
    assert "keys" in data
    assert "hits" in data
    assert "misses" in data
    assert "evictions" in data


def test_put_no_value_400(client: FlaskClient) -> None:
    """PUT without value in body returns 400."""
    r = client.put("/cache/k", json={})
    assert r.status_code == 400
    r = client.put("/cache/k", data=b"not json", content_type="application/json")
    assert r.status_code == 400


def test_put_value_not_string_400(client: FlaskClient) -> None:
    """PUT with non-string value returns 400."""
    r = client.put("/cache/k", json={"value": 123})
    assert r.status_code == 400


def test_put_invalid_ttl_400(client: FlaskClient) -> None:
    """PUT with ttl <= 0 or non-int returns 400."""
    r = client.put("/cache/k", json={"value": "v", "ttl": 0})
    assert r.status_code == 400
    r = client.put("/cache/k", json={"value": "v", "ttl": -1})
    assert r.status_code == 400


def test_put_with_ttl(client: FlaskClient) -> None:
    """PUT with ttl is accepted."""
    r = client.put("/cache/ttlkey", json={"value": "v", "ttl": 60})
    assert r.status_code == 200
    assert client.get("/cache/ttlkey").get_json()["value"] == "v"
