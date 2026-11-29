"""Reverse solutions must be independently substituted into real financial kernel."""
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast


def test_maximum_affordable_fixed_expense_is_verified():
    from app.financial_constraints import ConstraintSolveRequest, solve_financial_constraint
    c = BusinessCase(months=2, capital=1000, setup_cost=0, daily_orders=0,
                     marketing=0, fixed_cost=100)
    r = solve_financial_constraint(ConstraintSolveRequest(case=c, target='maximum_fixed_cost',
                                                          target_minimum_cash=0))
    assert r['feasible'] and r['value'] == 500
    result = monthly_forecast(c.model_copy(update={'fixed_cost': r['value']}))
    assert result['summary']['minimum_cash'] == 0
    assert r['residual_cash'] == 0


def test_required_additional_funding_includes_startup_shortfall():
    from app.financial_constraints import ConstraintSolveRequest, solve_financial_constraint
    c = BusinessCase(months=2, capital=100, setup_cost=200, daily_orders=0,
                     fixed_cost=0, marketing=0)
    r = solve_financial_constraint(ConstraintSolveRequest(case=c, target='minimum_added_capital',
                                                          target_minimum_cash=0))
    assert r['feasible'] and r['value'] == 100
    trial = c.model_copy(update={'capital': c.capital + r['value']})
    assert monthly_forecast(trial)['summary']['minimum_cash'] == 0


def test_fixed_rent_impossible_when_even_zero_fixed_cost_fails():
    from app.financial_constraints import ConstraintSolveRequest, solve_financial_constraint
    c = BusinessCase(capital=0, setup_cost=0, daily_orders=0, fixed_cost=500,
                     marketing=200, months=2)
    r = solve_financial_constraint(ConstraintSolveRequest(case=c, target='maximum_fixed_cost',
                                                          target_minimum_cash=0))
    assert not r['feasible'] and r['value'] is None


def test_capital_solver_rejects_funding_above_schema_maximum():
    from app.financial_constraints import ConstraintSolveRequest, solve_financial_constraint
    c = BusinessCase(capital=1e11, setup_cost=1e11, daily_orders=0, months=2,
                     fixed_cost=1e10)
    r = solve_financial_constraint(ConstraintSolveRequest(case=c, target='minimum_added_capital',
                                                          target_minimum_cash=0))
    assert not r['feasible']


def test_demand_solver_mode_recomputes_solution():
    from app.financial_constraints import ConstraintSolveRequest, solve_financial_constraint
    c = BusinessCase(months=2)
    r = solve_financial_constraint(ConstraintSolveRequest(case=c, target='minimum_daily_demand',
                                                          target_closing_cash=250000, by_month=2))
    assert r['feasible']
    result = monthly_forecast(c.model_copy(update={'daily_orders': r['value']}))
    assert result['monthly'][1]['closing_cash'] >= 250000
