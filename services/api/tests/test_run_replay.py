"""Saved Monte Carlo runs replay exactly without overwriting their historical data."""
from copy import deepcopy
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase
from app import storage
from app.simulation_replay import verify_simulation_run

client = TestClient(app)


def test_saved_run_contains_digest_and_exact_replay_preserves_original(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'runs.sqlite3')
    response = client.post('/api/v1/simulation/run', json={'case': BusinessCase(months=4).model_dump(),
                                                            'seed': 456, 'runs': 100})
    assert response.status_code == 200, response.text
    run_id = response.json()['run_id']
    original = client.get(f'/api/v1/runs/{run_id}').json()
    assert len(original['digest_sha256']) == 64
    replay = client.get(f'/api/v1/runs/{run_id}/replay')
    assert replay.status_code == 200
    assert replay.json()['valid'] is True
    assert replay.json()['digest_valid'] is True
    assert client.get(f'/api/v1/runs/{run_id}').json() == original


def test_simulation_replay_rejects_tampered_and_invalid_records():
    from app.proof import digest
    from app.simulation import simulate
    from app.models import Shock
    case = BusinessCase(months=3)
    record = {'kind': 'simulation', 'case': case.model_dump(mode='json'), 'shock': Shock().model_dump(mode='json'),
              'seed': 74, 'runs': 100, 'model_version': 'core-0.1.0',
              'result': simulate(case, seed=74, runs=100)}
    record['digest_sha256'] = digest(record)
    assert verify_simulation_run(record)['valid'] is True
    altered = deepcopy(record)
    altered['result']['summary']['cash_shortfall_frequency'] = .95
    assert verify_simulation_run(altered)['valid'] is False
    assert verify_simulation_run({'case': {'price': -1}})['valid'] is False


def test_legacy_unsigned_run_can_recompute_but_is_not_called_digest_verified():
    from app.simulation import simulate
    from app.models import Shock
    case = BusinessCase(months=3)
    legacy = {'case': case.model_dump(mode='json'), 'shock': Shock().model_dump(mode='json'),
              'seed': 3, 'runs': 100, 'model_version': 'core-0.1.0',
              'result': simulate(case, seed=3, runs=100)}
    outcome = verify_simulation_run(legacy)
    assert outcome['valid'] is True
    assert outcome['digest_valid'] is False
    assert outcome['integrity_status'] == 'legacy_unsigned_recomputation_only'
