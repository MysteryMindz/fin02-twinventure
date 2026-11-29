"""Core C22 financial report uses exact cost breakdown from core forecast."""
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast
from app.reporting import render_report

def test_report_reconciles_cost_breakdown_and_net_operating_profit():
    c=BusinessCase()
    report=render_report(c,Shock(),42,100)
    f=monthly_forecast(c)
    costs=f['cost_breakdown']
    assert '## 2A. Month-one cost reconciliation' in report
    for key in ('fixed_monthly_expenses','baseline_monthly_marketing','baseline_monthly_unit_procurement','baseline_monthly_expenses'):
        assert f'₹{costs[key]:,.2f}' in report
    assert costs['baseline_monthly_expenses']==173000
    assert costs['baseline_monthly_operating_profit']==14200
    assert 'Monthly procurement is charged once' in report

def test_report_costs_match_a_temporary_supply_cost_shock():
    c=BusinessCase()
    shock=Shock(supply_increase=.25,start_month=1,duration_months=1)
    report=render_report(c,shock,42,100)
    costs=monthly_forecast(c,shock)['cost_breakdown']
    assert f'₹{costs["baseline_monthly_unit_procurement"]:,.2f}' in report
    assert f'₹{costs["baseline_monthly_expenses"]:,.2f}' in report


def test_exported_report_discloses_modeled_setup_payback_or_not_reached():
    baseline=render_report(BusinessCase(),Shock(),42,100)
    assert 'Setup-spend payback: **not reached within 12 months**' in baseline
    fast=render_report(BusinessCase(daily_orders=100),Shock(),42,100)
    assert 'Setup-spend payback: **month 3**' in fast
