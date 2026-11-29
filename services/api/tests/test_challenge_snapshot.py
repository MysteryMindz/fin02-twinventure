"""Judge challenges and independent proofs must refer to the exact same case/attack."""
from copy import deepcopy
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast
from app.proof import digest

client = TestClient(app)


def test_challenge_reports_snapshot_fingerprint_and_proof_consistency(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'challenge-snapshot.sqlite3')
    base = BusinessCase(months=4)
    payload = {'case': base.model_dump(mode='json'), 'seed': 127, 'runs': 100,
               'grid_steps': 2, 'max_upfront_spend': 10000, 'target_cash': 0}
    response = client.post('/api/v1/challenges', json=payload)
    assert response.status_code == 200, response.text
    item = response.json()
    assert item['case_fingerprint_sha256'] == digest(item['controls']['case'])
    attack = Shock.model_validate(item['attack']['worst_feasible_shock'])
    independently = monthly_forecast(base, attack)['summary']
    assert item['challenged'] == independently
    proof = client.post('/api/v1/proofs', json={
        'case': item['controls']['case'], 'shock': attack.model_dump(), 'seed': 127, 'runs': 100})
    assert proof.status_code == 200
    assert proof.json()['forecast_summary'] == item['challenged']
    assert client.post('/api/v1/proofs/verify', json={'certificate': proof.json()}).json()['valid']
    changed = deepcopy(payload)
    changed['case']['daily_orders'] = 30
    newer = client.post('/api/v1/challenges', json=changed).json()
    assert newer['case_fingerprint_sha256'] != item['case_fingerprint_sha256']
    assert newer['baseline'] != item['baseline']
    assert client.get(f"/api/v1/challenges/{item['challenge_id']}/replay").json()['valid']


def test_challenge_records_separate_decision_contract_version_from_financial_model_version():
    from app.challenge_session import ChallengeRequest, calculate_challenge, verify_challenge
    req = ChallengeRequest(case=BusinessCase(months=3), runs=100, grid_steps=2)
    receipt = calculate_challenge(req)
    assert receipt['decision_contract_version'] == 'decision-1.1.0'
    assert receipt['model_version'] == 'core-0.1.0'
    assert verify_challenge({'controls': req.model_dump(mode='json'), 'result': receipt})['valid']
