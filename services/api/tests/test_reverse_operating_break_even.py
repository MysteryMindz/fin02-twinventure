"""C14 operating break-even demand uses operating profit, not runway cash."""
from fastapi.testclient import TestClient

from app.engine import monthly_forecast
from app.main import app
from app.models import BusinessCase, Shock

client = TestClient(app)


def solve(case, target_profit=0, month=1, shock=None):
    response = client.post('/api/v1/reverse/solve', json={
        'case': case.model_dump(mode='json'),
        'shock': (shock or Shock()).model_dump(mode='json'),
        'solve_for': 'operating_break_even', 'target_cash': target_profit,
        'by_month': month,
    })
    assert response.status_code == 200, response.text
    return response.json()


def test_operating_break_even_demand_substitutes_into_monthly_operating_profit():
    case = BusinessCase(months=1, capital=10_000_000, setup_cost=1_000_000,
                        fixed_cost=1_000, marketing=0, marketing_strength=0,
                        daily_orders=1, price=100, reference_price=100,
                        price_elasticity=0, variable_cost=50, operating_days=20,
                        capacity_per_day=100, staff_capacity_per_day=100,
                        stock_limit_per_month=2_000, demand_volatility=0,
                        cost_volatility=0)
    result = solve(case, target_profit=0)
    assert result['feasible'] is True
    assert result['minimum_modeled_daily_demand'] == 1
    forecast = monthly_forecast(case.model_copy(update={
        'daily_orders': result['minimum_modeled_daily_demand']}))
    profit = forecast['monthly'][0]['operating_profit']
    assert profit >= 0
    assert result['operating_profit_at_solution'] == round(profit, 2)
    assert 'capital and setup spending' in result['note']


def test_operating_break_even_reports_capacity_bound_infeasibility():
    case = BusinessCase(months=1, capital=10_000_000, setup_cost=0,
                        fixed_cost=100_000, marketing=0, marketing_strength=0,
                        daily_orders=1, price=100, reference_price=100,
                        price_elasticity=0, variable_cost=50, operating_days=20,
                        capacity_per_day=10, staff_capacity_per_day=10,
                        stock_limit_per_month=200, demand_volatility=0,
                        cost_volatility=0)
    result = solve(case)
    assert result['feasible'] is False
    assert result['maximum_achievable_operating_profit'] < 0
