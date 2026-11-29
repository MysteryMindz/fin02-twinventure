"""Independent arithmetic checks for Core cost transparency."""
from app.engine import monthly_forecast
from app.models import BusinessCase, Shock


def test_cost_breakdown_reconciles_with_month_one_kernel():
    out = monthly_forecast(BusinessCase())
    costs = out['cost_breakdown']
    row = out['monthly'][0]
    assert costs['starting_capital'] == 400000
    assert costs['setup_and_equipment_spending'] == 250000
    assert costs['opening_inventory_spending'] == 0
    assert costs['cash_after_startup'] == 150000
    assert costs['fixed_monthly_expenses'] == 80000
    assert costs['baseline_monthly_marketing'] == 15000
    assert costs['baseline_monthly_unit_procurement'] == 78000
    assert costs['baseline_monthly_operating_profit'] == 14200
    assert costs['baseline_monthly_expenses'] == 173000
    assert costs['baseline_monthly_operating_profit'] == row['revenue'] - costs['baseline_monthly_expenses']
    assert costs['cash_after_startup'] + row['operating_profit'] == row['closing_cash']


def test_cost_breakdown_does_not_double_count_shocked_marketing_or_supply():
    out = monthly_forecast(BusinessCase(), Shock(supply_increase=.2, marketing_change=.5))
    row = out['monthly'][0]
    costs = out['cost_breakdown']
    assert costs['baseline_monthly_unit_procurement'] == row['variable_costs']
    assert costs['baseline_monthly_marketing'] == row['marketing']
    assert costs['baseline_monthly_operating_profit'] == row['operating_profit']
