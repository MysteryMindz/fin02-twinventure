"""Hand-checkable edge conditions for financial reverse targets."""
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast
from app.decisions import reverse


def test_reverse_zero_demand_is_feasible_when_existing_cash_covers_target():
    case = BusinessCase(capital=100_000, setup_cost=0, fixed_cost=0,
                        marketing=0, variable_cost=150, price=120, months=2)
    result = reverse(case, Shock(), target_cash=50_000, by_month=2)
    assert result['feasible'] is True
    assert result['minimum_whole_daily_orders'] == 0
    assert result['cash_at_solution'] >= 50_000


def test_reverse_negative_contribution_cannot_buy_a_higher_cash_target():
    case = BusinessCase(capital=100_000, setup_cost=0, fixed_cost=0,
                        marketing=0, variable_cost=150, price=120, months=2)
    result = reverse(case, Shock(), target_cash=110_000, by_month=2)
    assert result['feasible'] is False
    assert result['maximum_achievable_cash'] == 100_000


def test_reverse_never_reports_unvalidated_demand_above_schema_limit():
    case = BusinessCase(capital=0, setup_cost=0, price=1, reference_price=1,
                        variable_cost=0, fixed_cost=0, marketing=0, marketing_strength=0,
                        capacity_per_day=10_000_000, staff_capacity_per_day=10_000_000,
                        stock_limit_per_month=1_000_000_000, operating_days=1,
                        months=1)
    result = reverse(case, Shock(), target_cash=20_000_000, by_month=1)
    assert result['feasible'] is False
    assert result['maximum_achievable_cash'] == 10_000_000

def test_reverse_displayed_demand_recomputes_to_meet_target():
    case = BusinessCase(capital=0, setup_cost=0, fixed_cost=0, marketing=0,
                        marketing_strength=0, price=100, reference_price=100,
                        variable_cost=0, operating_days=1, months=1)
    outcome = reverse(case, Shock(), target_cash=5010.04, by_month=1)
    assert outcome['feasible']
    displayed = outcome['minimum_modeled_daily_demand']
    recomputed = monthly_forecast(case.model_copy(update={'daily_orders':displayed}))
    assert recomputed['monthly'][0]['closing_cash'] >= 5010.04
    assert outcome['residual_cash'] >= 0
