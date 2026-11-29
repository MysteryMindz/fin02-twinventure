"""Public demo records must not cross browser sessions, even for identical cases."""
from fastapi.testclient import TestClient

from app import demo_safety, storage
from app.main import app
from app.models import BusinessCase


def _clear_demo_state():
    with demo_safety._lock:
        demo_safety._recent_requests.clear()
        getattr(demo_safety, "_demo_sessions", {}).clear()


def test_public_observations_are_only_visible_to_creator(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "records.sqlite3")
    _clear_demo_state()
    case = BusinessCase().model_dump()
    observation = {
        "case": case, "assumption": "daily_orders", "metric": "Synthetic test orders",
        "observed_value": 25, "unit": "orders/day", "sample_size": 5,
        "method": "Synthetic test case with five fictional sample rows",
        "source_type": "synthetic"
    }
    with TestClient(app) as creator, TestClient(app) as stranger:
        recorded = creator.post("/api/v1/validation/observations", json=observation)
        assert recorded.status_code == 200, recorded.text
        own = creator.post("/api/v1/validation/observations/list", json={"case": case})
        other = stranger.post("/api/v1/validation/observations/list", json={"case": case})
        assert [r["id"] for r in own.json()["observations"]] == [recorded.json()["id"]]
        assert other.status_code == 200
        assert other.json()["observations"] == []
    _clear_demo_state()


def test_public_saved_run_cannot_be_read_from_another_session(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "runs.sqlite3")
    _clear_demo_state()
    with TestClient(app) as creator, TestClient(app) as stranger:
        produced = creator.post("/api/v1/simulation/run", json={"runs": 100})
        assert produced.status_code == 200, produced.text
        url = "/api/v1/runs/" + produced.json()["run_id"]
        assert creator.get(url).status_code == 200
        assert stranger.get(url).status_code == 404
    _clear_demo_state()


def test_public_challenge_export_and_replay_require_creating_session(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "challenges.sqlite3")
    _clear_demo_state()
    with TestClient(app) as creator, TestClient(app) as stranger:
        produced = creator.post("/api/v1/challenges", json={"runs": 100, "grid_steps": 2})
        assert produced.status_code == 200, produced.text
        url = "/api/v1/challenges/" + produced.json()["challenge_id"]
        assert creator.get(url).status_code == 200
        assert creator.get(url + "/replay").json()["valid"] is True
        assert stranger.get(url).status_code == 404
        assert stranger.get(url + "/replay").status_code == 404
    _clear_demo_state()


def test_public_records_fail_closed_if_session_registry_is_lost(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "restart.sqlite3")
    _clear_demo_state()
    with TestClient(app) as client:
        produced = client.post("/api/v1/simulation/run", json={"runs": 100})
        assert produced.status_code == 200
        url = "/api/v1/runs/" + produced.json()["run_id"]
        assert client.get(url).status_code == 200
        with demo_safety._lock:
            demo_safety._demo_sessions.clear()
        assert client.get(url).status_code == 404
    _clear_demo_state()
