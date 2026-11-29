"""Public demo capacity tests: reverse proxies, replay and concurrent work."""
import threading

from fastapi.testclient import TestClient
from app import demo_safety
from app.main import app


def _clear_limits():
    with demo_safety._lock:
        demo_safety._recent_requests.clear()
        demo_safety._demo_sessions.clear()
        getattr(demo_safety, "_global_requests", []).clear()
        getattr(demo_safety, "_recent_heavy", {}).clear()
        getattr(demo_safety, "_global_heavy", []).clear()


def test_two_judges_behind_same_proxy_have_independent_post_allowances(monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    _clear_limits()
    with TestClient(app) as first, TestClient(app) as second:
        for i in range(24):
            result = first.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"})
            assert result.status_code == 200, (i, result.status_code, result.text)
        assert first.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"}).status_code == 429
        # Same socket peer (as happens behind a reverse proxy), independent cookie.
        allowed = second.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"})
        assert allowed.status_code == 200, allowed.text
        # Forwarded client headers must not be blindly trusted to evade throttles.
        bypass = first.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"},
                            headers={"X-Forwarded-For": "203.0.113.123"})
        assert bypass.status_code == 429
    _clear_limits()


def test_expensive_challenge_get_replay_has_per_session_budget(monkeypatch, tmp_path):
    from app import storage
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "replay.sqlite3")
    _clear_limits()
    with TestClient(app) as client:
        challenge = client.post("/api/v1/challenges", json={"runs": 100, "grid_steps": 2})
        assert challenge.status_code == 200, challenge.text
        replay_url = "/api/v1/challenges/" + challenge.json()["challenge_id"] + "/replay"
        responses = [client.get(replay_url) for _ in range(14)]
        assert any(r.status_code == 429 for r in responses), [r.status_code for r in responses]
        assert responses[-1].headers.get("Retry-After")
        assert client.get("/health").status_code == 200
    _clear_limits()


def test_global_expensive_concurrency_rejects_overlap(monkeypatch, tmp_path):
    from app import main as api_main, storage
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "concurrency.sqlite3")
    monkeypatch.setattr(demo_safety, "_MAX_HEAVY_INFLIGHT", 1, raising=False)
    _clear_limits()
    entered = threading.Event()
    release = threading.Event()
    first_result = []
    original = api_main.simulate

    def held_simulation(*args, **kwargs):
        entered.set()
        if not release.wait(timeout=8):
            raise RuntimeError("Test failed to release held simulation")
        return original(*args, **kwargs)

    monkeypatch.setattr(api_main, "simulate", held_simulation)

    def first_client_request():
        with TestClient(app) as client:
            first_result.append(client.post("/api/v1/simulation/run", json={"runs": 100}))

    thread = threading.Thread(target=first_client_request)
    thread.start()
    try:
        assert entered.wait(timeout=5), "First calculation did not start"
        with TestClient(app) as second:
            busy = second.post("/api/v1/simulation/run", json={"runs": 100})
        assert busy.status_code == 503, busy.text
        assert busy.headers.get("Retry-After")
    finally:
        release.set()
        thread.join(timeout=8)
    assert not thread.is_alive()
    assert first_result[0].status_code == 200, first_result[0].text
    _clear_limits()


def test_global_quota_prevents_new_cookie_flood(monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(demo_safety, "_MAX_GLOBAL_POSTS_PER_WINDOW", 3)
    _clear_limits()
    with TestClient(app) as first, TestClient(app) as second, TestClient(app) as third:
        for client in (first, second, third):
            assert client.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"}).status_code == 200
        with TestClient(app) as fourth:
            refused = fourth.post("/api/v1/lineage", json={"case": {}, "metric": "revenue"})
            assert refused.status_code == 429
            assert fourth.get("/health").status_code == 200
    _clear_limits()


def test_public_database_failure_has_safe_response(tmp_path, monkeypatch):
    import sqlite3
    from app import storage
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    _clear_limits()

    def unavailable():
        raise sqlite3.OperationalError("SECRET-DB-PATH: simulated unavailable database")

    monkeypatch.setattr(storage, "connect", unavailable)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/api/v1/simulation/run", json={"runs": 100})
        assert response.status_code == 503, response.text
        assert "SECRET-DB-PATH" not in response.text
        assert "storage" in response.json()["detail"].lower()
        assert client.get("/health").status_code == 200
    _clear_limits()


def test_sensitivity_and_copilot_routes_share_compute_budget(monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(demo_safety, "_MAX_HEAVY_PER_SESSION", 1)
    _clear_limits()
    calls = [
        ("/api/v1/evidence/priorities", {"case": {}}),
        ("/api/v1/validation/missions", {"case": {}}),
        ("/api/v1/copilot/ask", {"case": {}, "question": "What evidence should I validate first?"}),
    ]
    for endpoint, payload in calls:
        _clear_limits()
        with TestClient(app) as client:
            one = client.post(endpoint, json=payload)
            assert one.status_code == 200, (endpoint, one.status_code, one.text)
            two = client.post(endpoint, json=payload)
            assert two.status_code == 429, (endpoint, two.status_code, two.text)
    _clear_limits()
