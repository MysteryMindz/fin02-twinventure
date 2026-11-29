from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase


client = TestClient(app)


def test_judge_challenge_saves_controls_and_replays_exact_result(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'challenge.sqlite3')
    case = BusinessCase(capital=100000, setup_cost=10000, daily_orders=20, staff_capacity_per_day=15)
    inputs = {'case': case.model_dump(), 'seed': 71, 'runs': 100, 'target_cash': 0,
              'max_upfront_spend': 1000, 'max_demand_drop': .4, 'max_competitor_pressure': .2,
              'max_supply_increase': .3, 'shock_budget': 1.0, 'grid_steps': 3}
    response = client.post('/api/v1/challenges', json=inputs)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result['challenge_id']
    assert result['controls']['seed'] == 71
    assert result['controls']['case']['staff_capacity_per_day'] == 15
    assert result['rescue']['status'] == 'no_feasible_rescue_within_actions_and_budget'
    assert result['missions']['status'] == 'proposed_not_executed'
    assert result['missions']['missions'][0]['critical_assumption']
    assert [step['event'] for step in result['event_log']] == [
        'case_validated', 'bounded_attack', 'autopsy', 'reverse_solve', 'rescue_search',
        'validation_missions']
    replay = client.get(f"/api/v1/challenges/{result['challenge_id']}/replay")
    assert replay.status_code == 200
    assert replay.json()['valid'] is True
    assert replay.json()['digest_sha256'] == result['digest_sha256']
    exported = client.get(f"/api/v1/challenges/{result['challenge_id']}")
    assert exported.status_code == 200
    assert exported.json()['result']['digest_sha256'] == result['digest_sha256']
    assert exported.json()['controls'] == result['controls']


def test_seeded_surprise_is_repeatable_and_rejects_invalid_bounds():
    payload = {'case': BusinessCase().model_dump(), 'seed': 2026}
    a = client.post('/api/v1/challenges/surprise', json=payload)
    b = client.post('/api/v1/challenges/surprise', json=payload)
    assert a.status_code == b.status_code == 200
    assert a.json() == b.json()
    assert 0 <= a.json()['max_demand_drop'] <= .6
    assert client.post('/api/v1/challenges', json={'case': payload['case'], 'shock_budget': -1}).status_code == 422


def test_challenge_accepts_six_independent_founder_controls_and_zero_capacity(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'challenge.sqlite3')
    case = BusinessCase(capital=75000, price=145, marketing=3000, daily_orders=12,
                        staff_capacity_per_day=0, capacity_per_day=25)
    payload = {'case': case.model_dump(), 'runs': 100, 'grid_steps': 2,
               'max_demand_drop': .2, 'max_competitor_pressure': .1,
               'max_supply_increase': .15, 'shock_budget': .8,
               'max_upfront_spend': 0, 'target_cash': 80000}
    response = client.post('/api/v1/challenges', json=payload)
    assert response.status_code == 200, response.text
    result = response.json()
    for key in ('capital', 'price', 'marketing', 'daily_orders',
                'staff_capacity_per_day', 'capacity_per_day'):
        assert result['controls']['case'][key] == getattr(case, key)
    assert result['baseline']['maximum_monthly_capacity'] == 0
    assert result['baseline']['total_revenue'] == 0
    assert result['rescue']['status'] in {
        'no_feasible_rescue_within_actions_and_budget', 'feasible_candidate_found'}
    assert client.get(f"/api/v1/challenges/{result['challenge_id']}/replay").json()['valid']


def test_challenge_replay_rejects_tampered_result_and_missing_id(tmp_path, monkeypatch):
    from app import storage
    from app.challenge_session import verify_challenge
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'challenge.sqlite3')
    created = client.post('/api/v1/challenges', json={'runs': 100, 'grid_steps': 2}).json()
    record = storage.get_run(created['challenge_id'])
    record['result']['baseline']['closing_cash'] += 1
    assert verify_challenge(record)['valid'] is False
    assert client.get('/api/v1/challenges/nonexistent/replay').status_code == 404
