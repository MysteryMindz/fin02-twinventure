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
        own_report = creator.post('/api/v1/reports', json={'case': case, 'runs': 100})
        other_report = stranger.post('/api/v1/reports', json={'case': case, 'runs': 100})
        assert own_report.status_code == other_report.status_code == 200
        assert 'Synthetic test orders' in own_report.text
        assert 'synthetic_fixture' in own_report.text
        assert 'Synthetic test orders' not in other_report.text
        changed = {**case, 'daily_orders': case['daily_orders'] + 1}
        changed_report = creator.post('/api/v1/reports', json={'case': changed, 'runs': 100})
        assert changed_report.status_code == 200
        assert 'Synthetic test orders' not in changed_report.text
        def mission(client, selected):
            response = client.post('/api/v1/validation/missions', json={'case': selected})
            assert response.status_code == 200
            return next(m for m in response.json()['missions'] if m['critical_assumption'] == 'daily_orders')
        mine = mission(creator, case)
        assert mine['user_record_count'] == 1
        assert mine['user_reported_sample_total'] == 5
        assert mine['record_status'] == 'user_records_logged_unverified'
        assert mine['external_verification'] is False
        assert mission(stranger, case)['user_record_count'] == 0
        assert mission(creator, changed)['user_record_count'] == 0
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
        replay_url = url + "/replay"
        assert creator.get(replay_url).json()["valid"] is True
        assert stranger.get(replay_url).status_code == 404
        unrelated = stranger.post("/api/v1/simulation/run", json={"runs": 100,
                                      "parent_run_id": produced.json()["run_id"]})
        assert unrelated.status_code == 200
        assert unrelated.json()["lineage"]["parent_run_id"] is None
        assert unrelated.json()["lineage"]["scenario_history"] == []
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


def test_public_observation_write_requires_synthetic_label(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "synthetic-only.sqlite3")
    _clear_demo_state()
    data = {
        "case": BusinessCase().model_dump(), "assumption": "daily_orders",
        "metric": "Reported orders/day", "observed_value": 20,
        "unit": "orders/day", "sample_size": 14,
        "method": "Reported till receipt counts over two weeks",
        "source_type": "reported_observation",
        "start_date": "2026-11-01", "end_date": "2026-11-14",
        "source_note": "Sensitive real-world customer till ledger",
    }
    with TestClient(app) as client:
        denied = client.post("/api/v1/validation/observations", json=data)
        assert denied.status_code == 403, denied.text
        allowed = client.post("/api/v1/validation/observations", json={
            **data, "source_type": "synthetic",
        })
        assert allowed.status_code == 200, allowed.text
    _clear_demo_state()


def test_public_pilot_apply_rejects_observed_but_accepts_synthetic(tmp_path, monkeypatch):
    monkeypatch.setenv("VENTURETWIN_PUBLIC_DEMO", "1")
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "synthetic-pilot.sqlite3")
    _clear_demo_state()
    stem = "date,orders,open_day,source_type\\n2026-11-01,20,1,"
    stem = stem.replace("\\n", "\n")
    with TestClient(app) as client:
        observed = client.post("/api/v1/evidence/apply-update", json={
            "case": BusinessCase().model_dump(),
            "csv_text": stem + "observed", "accept_update": True,
        })
        assert observed.status_code == 403, observed.text
        synthetic = client.post("/api/v1/evidence/apply-update", json={
            "case": BusinessCase().model_dump(),
            "csv_text": stem + "synthetic", "accept_update": True,
        })
        assert synthetic.status_code == 200, synthetic.text
    _clear_demo_state()
