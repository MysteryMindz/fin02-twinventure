"""Opt-in model must reconcile operational and financial ledgers."""
import pytest
from pydantic import ValidationError
from app.models import BusinessCase
from app.working_capital import WorkingCapitalPlan, project_working_capital


def test_integrated_costs_match_inventory_ledger_and_baseline_fixture():
    from app.financial_integration import IntegratedFinanceRequest, project_integrated_finance, StartupCostAllocation
    c = BusinessCase(months=1, daily_orders=10, operating_days=10, capital=10000,
                     setup_cost=2000, price=100, reference_price=100,
                     variable_cost=20, fixed_cost=500, marketing=0, marketing_strength=0)
    p = WorkingCapitalPlan(case=c, initial_inventory_units=100, maximum_storage_units=500,
                           reorder_quantity_units=0, reorder_point_units=0)
    req = IntegratedFinanceRequest(plan=p, startup=StartupCostAllocation(equipment=1200, deposits=800))
    output = project_integrated_finance(req)
    costs = output['cost_breakdown']
    ledger = project_working_capital(p)
    assert costs['opening_inventory_spending'] == 2000
    assert costs['equipment_spending'] == 1200
    assert costs['deposits_and_setup'] == 800
    assert costs['cash_after_startup_and_inventory'] == 6000
    assert output['deterministic']['summary'] == ledger['summary']
    assert costs['month_one_operating_profit'] == 7500
    assert output['deterministic']['monthly'][0]['orders'] == 100
    assert output['deterministic']['monthly'][0]['closing_cash'] == 15500


def test_inventory_already_in_setup_is_not_double_charged():
    from app.financial_integration import IntegratedFinanceRequest, project_integrated_finance
    p = WorkingCapitalPlan(initial_inventory_units=100, inventory_already_in_setup_cost=True)
    output = project_integrated_finance(IntegratedFinanceRequest(plan=p))
    assert output['cost_breakdown']['opening_inventory_spending'] == 0
    assert output['cost_breakdown']['opening_inventory_units'] == 100


def test_allocation_cannot_exceed_total_setup():
    from app.financial_integration import StartupCostAllocation, IntegratedFinanceRequest
    with pytest.raises(ValidationError):
        IntegratedFinanceRequest(plan=WorkingCapitalPlan(case=BusinessCase(setup_cost=200)),
                                 startup=StartupCostAllocation(equipment=201))


def test_stochastic_and_deterministic_models_share_operational_constraints():
    from app.financial_integration import IntegratedFinanceRequest, project_integrated_finance
    c = BusinessCase(months=2, daily_orders=1000, operating_days=25, stock_limit_per_month=20,
                     demand_volatility=0, cost_volatility=0)
    p = WorkingCapitalPlan(case=c, initial_inventory_units=10, reorder_quantity_units=0)
    r = project_integrated_finance(IntegratedFinanceRequest(plan=p, seed=9, runs=100))
    assert r['deterministic']['monthly'][0]['orders'] == 10
    assert r['stochastic']['monthly'][0]['orders']['p90'] == 10
    assert r['stochastic']['monthly'][1]['orders']['p90'] == 0
    assert r['stochastic']['seed'] == 9
    assert r == project_integrated_finance(IntegratedFinanceRequest(plan=p, seed=9, runs=100))


def test_inventory_claimed_in_setup_must_fit_total_setup_spend():
    from app.financial_integration import IntegratedFinanceRequest
    case=BusinessCase(capital=10000,setup_cost=100,variable_cost=50)
    p=WorkingCapitalPlan(case=case,initial_inventory_units=100,
                         inventory_already_in_setup_cost=True)
    with pytest.raises(ValidationError):
        IntegratedFinanceRequest(plan=p)


def test_unpaid_purchases_and_uncollected_sales_remain_visible():
    from app.financial_integration import IntegratedFinanceRequest, project_integrated_finance
    c=BusinessCase(months=1,capital=10000,setup_cost=0,daily_orders=5,
                   operating_days=10,price=100,reference_price=100,
                   variable_cost=10,fixed_cost=0,marketing=0,marketing_strength=0)
    p=WorkingCapitalPlan(case=c,initial_inventory_units=50,maximum_storage_units=100,
                         reorder_quantity_units=50,reorder_point_units=10,
                         customer_collection_delay_months=1,supplier_credit_months=1)
    r=project_integrated_finance(IntegratedFinanceRequest(plan=p,runs=100))
    ledger=r['deterministic']
    assert ledger['monthly'][0]['orders']==50
    assert ledger['monthly'][0]['customer_cash_collected']==0
    assert ledger['summary']['uncollected_revenue']==5000
    assert ledger['summary']['unpaid_inventory_purchases']==500
    assert ledger['summary']['closing_cash']==9500


def test_explicit_equipment_plus_included_inventory_cannot_overlap_setup():
    from app.financial_integration import StartupCostAllocation, IntegratedFinanceRequest
    c=BusinessCase(capital=10000,setup_cost=6000,variable_cost=50)
    p=WorkingCapitalPlan(case=c,initial_inventory_units=100,
                         inventory_already_in_setup_cost=True)
    with pytest.raises(ValidationError):
        IntegratedFinanceRequest(plan=p,startup=StartupCostAllocation(equipment=2000))
