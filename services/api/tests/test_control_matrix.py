"""Independent PS-FIN-02 six-input change matrix, computed from a synthetic fixture."""
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast

client = TestClient(app)


def test_six_ps_knobs_each_exercise_a_distinct_financial_response():
    response = client.get('/api/v1/evaluation/benchmarks')
    assert response.status_code == 200
    document = response.json()
    assert document['fixture'] == 'synthetic coffee kiosk'
    matrix = document['six_input_checks']
    assert {x['driver'] for x in matrix} == {
        'daily_orders', 'price', 'marketing', 'variable_cost', 'competitor_multiplier', 'capital'
    }
    assert all(item['pass'] for item in matrix)
    for check in matrix:
        assert check['baseline_inputs'][check['driver']] != check['changed_inputs'][check['driver']]
        assert check['measured_response']
        assert check['before'] != check['after']
    assert 'not' in document['six_input_limitations'].lower()


def test_six_input_results_are_computed_from_actual_financial_model():
    result = client.get('/api/v1/evaluation/benchmarks').json()
    base = BusinessCase()
    assert result['six_input_checks']
    for row in result['six_input_checks']:
        before_case = BusinessCase.model_validate(row['baseline_inputs'])
        changed_case = BusinessCase.model_validate(row['changed_inputs'])
        metric = row['measured_response']
        before = monthly_forecast(before_case)['summary'][metric]
        after = monthly_forecast(changed_case)['summary'][metric]
        assert row['before'] == before
        assert row['after'] == after


def test_competitor_and_supply_stresses_affect_cash_independently():
    case = BusinessCase()
    assert monthly_forecast(case, Shock(competitor_pressure=.2))['summary']['closing_cash'] != monthly_forecast(case)['summary']['closing_cash']
    assert monthly_forecast(case, Shock(supply_increase=.2))['summary']['closing_cash'] != monthly_forecast(case)['summary']['closing_cash']
