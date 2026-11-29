"""Core C14 additional funding and affordable fixed-expense reverse solvers."""
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast

client=TestClient(app)


def solve(case, solve_for, target, month=12, shock=None):
    response=client.post('/api/v1/reverse/solve',json={
        'case':case.model_dump(mode='json'), 'shock':(shock or Shock()).model_dump(mode='json'),
        'solve_for':solve_for,'target_cash':target,'by_month':month})
    assert response.status_code==200,response.text
    return response.json()


def test_required_capital_recomputes_terminal_cash_and_reports_extra_funds():
    case=BusinessCase()
    base=monthly_forecast(case)['monthly'][11]['closing_cash']
    result=solve(case,'capital',base+50000)
    assert result['solve_for']=='capital'
    assert result['feasible'] is True
    assert result['additional_capital_required']==50000
    assert result['required_total_capital']==450000
    verified=monthly_forecast(case.model_copy(update={'capital':result['required_total_capital']}))
    assert verified['monthly'][11]['closing_cash']>=base+50000


def test_max_fixed_expense_limit_is_validated_by_recalculation():
    case=BusinessCase()
    result=solve(case,'fixed_cost',0)
    assert result['solve_for']=='fixed_cost'
    assert result['feasible'] is True
    assert result['maximum_fixed_cost_per_month']>=case.fixed_cost
    varied=case.model_copy(update={'fixed_cost':result['maximum_fixed_cost_per_month']})
    actual=monthly_forecast(varied)['monthly'][11]['closing_cash']
    assert actual>=-0.02
    assert result['cash_at_solution']==actual


def test_fixed_cost_solver_reports_impossible_target_honestly():
    result=solve(BusinessCase(),'fixed_cost',2_000_000)
    assert result['feasible'] is False
    assert result['solve_for']=='fixed_cost'
    assert 'reason' in result


def test_original_demand_reverse_contract_still_works():
    response=solve(BusinessCase(),'daily_orders',0)
    assert 'minimum_whole_daily_orders' in response
    assert response['feasible'] is True


def test_unknown_solver_variable_rejected_by_schema():
    r=client.post('/api/v1/reverse/solve',json={'case':{},'solve_for':'magic','target_cash':0,'by_month':12})
    assert r.status_code==422


def test_minimum_price_solver_recomputes_and_cent_below_fails():
    case=BusinessCase(months=1,capital=0,setup_cost=0,daily_orders=10,
                      operating_days=10,price=10,reference_price=10,
                      price_elasticity=0,marketing=0,marketing_strength=0,
                      fixed_cost=1000,variable_cost=0,capacity_per_day=10,
                      staff_capacity_per_day=10,demand_volatility=0,cost_volatility=0)
    result=solve(case,'price',1000,month=1)
    assert result['feasible'] is True
    assert result['minimum_sampled_price']==20
    assert result['cash_at_solution']>=1000
    actual=monthly_forecast(case.model_copy(update={'price':result['minimum_sampled_price']}))['monthly'][0]['closing_cash']
    below=monthly_forecast(case.model_copy(update={'price':19.99}))['monthly'][0]['closing_cash']
    assert actual==result['cash_at_solution']
    assert below<1000
    assert 'not a global optimum' in result['note']


def test_minimum_price_solver_reports_infeasible_bound_honestly():
    case=BusinessCase(months=1,capital=0,setup_cost=0,daily_orders=1,
                      operating_days=1,price=10,reference_price=10,
                      price_elasticity=0,marketing=0,marketing_strength=0,
                      fixed_cost=0,variable_cost=0,capacity_per_day=1,
                      staff_capacity_per_day=1,demand_volatility=0,cost_volatility=0)
    result=solve(case,'price',1e11,month=1)
    assert result['feasible'] is False
    assert result['solve_for']=='price'
    assert result['maximum_sampled_cash']<1e11
