"""Experiment costs and proposed mission plans are editable, never observed research."""
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase
from app.decisions import priorities

client = TestClient(app)


def test_adjusting_experiment_cost_reorders_priorities_without_mutating_case():
    case = BusinessCase()
    original = priorities(case)
    initial = {entry['assumption']: entry for entry in original['priorities']}
    custom = priorities(case, {'daily_orders': 1000000})
    updated = {entry['assumption']: entry for entry in custom['priorities']}
    assert updated['daily_orders']['priority_heuristic'] < initial['daily_orders']['priority_heuristic']
    assert updated['daily_orders']['estimated_experiment_budget'] == 1000000
    assert updated['daily_orders']['estimated_experiment_budget'] != original['priorities'][0]['estimated_experiment_budget']
    assert case.daily_orders == 60


def test_budget_override_is_shared_across_priority_and_validation_routes():
    payload = {'case': BusinessCase().model_dump(mode='json'), 'experiment_costs': {'daily_orders': 7600}}
    ranked = client.post('/api/v1/evidence/priorities', json=payload)
    mission = client.post('/api/v1/validation/missions', json=payload)
    assert ranked.status_code == mission.status_code == 200
    demand = next(p for p in ranked.json()['priorities'] if p['assumption'] == 'daily_orders')
    assert demand['estimated_experiment_budget'] == 7600
    for plan in mission.json()['missions']:
        assert plan['proposed_budget'] == next(p['estimated_experiment_budget'] for p in ranked.json()['priorities'] if p['assumption'] == plan['critical_assumption'])
        assert plan['model_assumption_to_update'] == plan['critical_assumption']
        assert plan['execution_status'] == 'proposed_not_executed'
        assert plan['external_verification'] is False


def test_cost_overrides_reject_unknown_negative_nonfinite_and_excessive_values():
    case = BusinessCase().model_dump(mode='json')
    for costs in ({'imaginary_field': 500}, {'daily_orders': -1}, {'daily_orders': 10000001}, {'daily_orders': 'NaN'}):
        assert client.post('/api/v1/evidence/priorities', json={'case': case, 'experiment_costs': costs}).status_code == 422
        assert client.post('/api/v1/validation/missions', json={'case': case, 'experiment_costs': costs}).status_code == 422


def test_challenge_retains_custom_mission_costs_in_immutable_controls(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'mission_budget.sqlite3')
    payload = {'case': BusinessCase(months=3).model_dump(mode='json'), 'runs': 100, 'grid_steps': 2,
               'experiment_costs': {'daily_orders': 7900}}
    response = client.post('/api/v1/challenges', json=payload)
    assert response.status_code == 200, response.text
    output = response.json()
    assert output['controls']['experiment_costs'] == {'daily_orders': 7900}
    assert client.get(f"/api/v1/challenges/{output['challenge_id']}/replay").json()['valid']
