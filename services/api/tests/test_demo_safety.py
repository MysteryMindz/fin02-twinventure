"""Basic public-demo protections. These do not imply production authorization."""
from fastapi.testclient import TestClient

from app.main import app
from app import demo_safety


def test_public_mode_rejects_oversized_requests(monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    with TestClient(app) as client:
        r = client.post(
            "/api/v1/finance/forecast",
            content=b"{}",
            headers={"Content-Length": "512001"},
        )
    assert r.status_code == 413


def test_public_mode_limit_and_health_bypass(monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    with demo_safety._lock:
        demo_safety._recent_requests.clear()
    with TestClient(app) as client:
        for i in range(24):
            r = client.post("/api/v1/lineage", json={"case": {}})
            assert r.status_code in (200, 422), (i, r.status_code, r.text)
        assert client.post("/api/v1/lineage", json={"case": {}}).status_code == 429
        assert client.get("/health").status_code == 200
    with demo_safety._lock:
        demo_safety._recent_requests.clear()


def test_local_mode_not_rate_limited(monkeypatch):
    monkeypatch.delenv("VENTURETWIN_PUBLIC_DEMO", raising=False)
    with demo_safety._lock:
        demo_safety._recent_requests.clear()
    with TestClient(app) as client:
        for _ in range(26):
            assert client.post("/api/v1/lineage", json={"case": {}}).status_code in (200, 422)
