"""Offline synthetic release-flow regression; no real demand evidence claim."""
from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase


client = TestClient(app)


def test_offline_attack_mission_pilot_priority_and_proof_flow(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'flow.sqlite3')
    case = BusinessCase(months=6)
    challenge = client.post('/api/v1/challenges', json={
        'case': case.model_dump(), 'seed': 91, 'runs': 100, 'grid_steps': 3,
        'max_upfront_spend': 1000}).json()
    assert challenge['challenge_id']
    assert challenge['attack']['worst_feasible_shock']
    assert challenge['autopsy']['stages']
    assert challenge['rescue']['status']
    assert challenge['missions']['status'] == 'proposed_not_executed'
    old = client.get(f"/api/v1/challenges/{challenge['challenge_id']}").json()

    pilot = ('date,orders,open_day,source_type\n'
             '2026-11-01,30,1,synthetic\n2026-11-02,26,1,synthetic\n')
    revision = client.post('/api/v1/evidence/apply-update', json={
        'case': case.model_dump(), 'csv_text': pilot, 'accept_update': True})
    assert revision.status_code == 200, revision.text
    updated = revision.json()['new_case']
    assert updated['daily_orders'] != case.daily_orders
    assert updated['assumption_sources']['daily_orders']['basis'] == 'synthetic'
    priorities = client.post('/api/v1/evidence/priorities', json={'case': updated})
    assert priorities.status_code == 200
    assert priorities.json()['priorities']
    proof = client.post('/api/v1/proofs', json={'case': updated, 'runs': 100, 'seed': 91})
    assert proof.status_code == 200
    assert client.post('/api/v1/proofs/verify', json={'certificate': proof.json()}).json()['valid']
    assert client.get(f"/api/v1/challenges/{challenge['challenge_id']}").json() == old
    assert client.get(f"/api/v1/challenges/{challenge['challenge_id']}/replay").json()['valid']
