"""Timed rescue charges costs at commitment and delays effects by lead time."""
from app.models import BusinessCase
from app.operations_simulation import OperationsSimulation, simulate_operations


def simple_plan():
    c = BusinessCase(months=3, capital=20000, setup_cost=0, daily_orders=10,
                     operating_days=10, price=100, reference_price=100, marketing=0,
                     marketing_strength=0, fixed_cost=1000, variable_cost=0,
                     demand_volatility=0, cost_volatility=0)
    return OperationsSimulation(case=c, initial_inventory_units=1000,
                                reorder_quantity_units=0, runs=100, seed=42)


def test_cost_spend_exactly_in_activation_month_and_no_prior_benefit():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    p = simple_plan()
    r = rescue_timed_operations(TimedRescueRequest(plan=p, activation_month=3,
                                                  max_upfront_spend=5000))
    fixed = next(c for c in r['candidates'] if c['action']=='reduce_fixed_10pct')
    unchanged = next(c for c in r['candidates'] if c['action']=='unchanged')
    assert fixed['assumed_upfront_cost'] == 5000
    assert fixed['activation_month'] == 3
    assert fixed['monthly_cash_delta_p50'][0] == 0
    assert fixed['monthly_cash_delta_p50'][1] == 0
    assert fixed['monthly_cash_delta_p50'][2] == -4900
    assert unchanged['paired']['delta_closing_cash']['p50'] == 0
    assert unchanged['paired']['identical_model_zero_delta']


def test_lead_time_delays_benefit_but_keeps_commitment_cost_in_activation_month():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    result = rescue_timed_operations(TimedRescueRequest(
        plan=simple_plan(), activation_month=1, lead_time_months=1,
        max_upfront_spend=5000))
    fixed = next(c for c in result['candidates'] if c['action']=='reduce_fixed_10pct')
    assert fixed['activation_month'] == 1
    assert fixed['effective_benefit_month'] == 2
    assert fixed['monthly_cash_delta_p50'][0] == -5000
    assert fixed['monthly_cash_delta_p50'][1] > fixed['monthly_cash_delta_p50'][0]


def test_zero_lead_time_preserves_existing_same_month_benefit():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    result = rescue_timed_operations(TimedRescueRequest(
        plan=simple_plan(), activation_month=2, lead_time_months=0,
        max_upfront_spend=5000))
    fixed = next(c for c in result['candidates'] if c['action']=='reduce_fixed_10pct')
    assert fixed['effective_benefit_month'] == 2
    assert fixed['monthly_cash_delta_p50'][0] == 0
    assert fixed['monthly_cash_delta_p50'][1] > -5000


def test_lead_time_is_bounded_to_twelve_months():
    import pytest
    from pydantic import ValidationError
    from app.operational_decisions import TimedRescueRequest
    with pytest.raises(ValidationError):
        TimedRescueRequest(plan=simple_plan(), lead_time_months=13)


def test_lead_time_beyond_horizon_has_no_modeled_benefit():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    result = rescue_timed_operations(TimedRescueRequest(
        plan=simple_plan(), activation_month=1, lead_time_months=12,
        max_upfront_spend=5000))
    fixed = next(c for c in result['candidates'] if c['action']=='reduce_fixed_10pct')
    assert fixed['effective_benefit_month'] == 13
    assert len(fixed['monthly_cash_delta_p50']) == simple_plan().case.months
    assert all(delta == -5000 for delta in fixed['monthly_cash_delta_p50'])


def test_budget_excludes_costly_actions_and_records_no_solution():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    p = simple_plan().model_copy(update={'case':simple_plan().case.model_copy(update={
        'capital': 0, 'fixed_cost':100000})})
    r = rescue_timed_operations(TimedRescueRequest(plan=p, activation_month=2,
                                      max_upfront_spend=0, max_shortfall_frequency=0))
    assert all(c['assumed_upfront_cost']==0 for c in r['candidates'])
    assert r['recommended'] is None
    assert r['status']=='no_feasible_rescue_within_actions_and_budget'


def test_activation_month_beyond_horizon_rejected():
    import pytest
    from pydantic import ValidationError
    from app.operational_decisions import TimedRescueRequest
    with pytest.raises(ValidationError):
        TimedRescueRequest(plan=simple_plan(), activation_month=4)


def test_paired_results_reproducible_and_capacity_bounded():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    p = simple_plan()
    req = TimedRescueRequest(plan=p, activation_month=1, max_upfront_spend=20000)
    a = rescue_timed_operations(req)
    b = rescue_timed_operations(req)
    assert a == b
    for candidate in a['candidates']:
        assert candidate['summary']['cash_shortfall_frequency'] >= 0
        assert candidate['summary']['cash_shortfall_frequency'] <= 1


def test_equipment_expansion_cannot_increase_staff_limited_throughput():
    p = simple_plan()
    constrained = p.model_copy(update={'case':p.case.model_copy(update={
        'capacity_per_day':5, 'staff_capacity_per_day':5})})
    r = simulate_operations(constrained,policy={'activation_month':1,
                          'capacity_multiplier':1.25,'upfront_spend':0})
    assert all(m['orders']['p90'] <= 50 for m in r['monthly'])


def test_timed_price_action_changes_demand_only_after_activation():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    p = simple_plan()
    result = rescue_timed_operations(TimedRescueRequest(plan=p,activation_month=2,max_upfront_spend=0))
    names = {x['action'] for x in result['candidates']}
    assert 'price_plus_5pct' in names
    assert 'marketing_minus_20pct' in names
    baseline = simulate_operations(p)
    priced = simulate_operations(p,policy={'activation_month':2,'price_multiplier':1.05,'upfront_spend':0})
    assert priced['monthly'][0] == baseline['monthly'][0]
    assert priced['monthly'][1]['orders']['p50'] < baseline['monthly'][1]['orders']['p50']
    assert priced['monthly'][1]['cash']['p50'] != baseline['monthly'][1]['cash']['p50']


def test_timed_marketing_responds_without_charging_before_activation():
    p = simple_plan().model_copy(update={'case':simple_plan().case.model_copy(update={
        'marketing':1000,'reference_marketing':1000,'marketing_strength':.35})})
    base = simulate_operations(p)
    changed = simulate_operations(p,policy={'activation_month':3,'marketing_multiplier':1.2,'upfront_spend':0})
    assert changed['monthly'][0] == base['monthly'][0]
    assert changed['monthly'][1] == base['monthly'][1]
    assert changed['monthly'][2]['orders']['p50'] > base['monthly'][2]['orders']['p50']


def test_timed_actions_respect_business_schema_bounds():
    from app.operational_decisions import TimedRescueRequest, rescue_timed_operations
    p=simple_plan()
    bounded=p.model_copy(update={'case':p.case.model_copy(update={
        'price':1e8,'reference_price':1e8,'capacity_per_day':1e7,
        'marketing':1e10,'reference_marketing':1e10})})
    result=rescue_timed_operations(TimedRescueRequest(plan=bounded,activation_month=2,
                                                      max_upfront_spend=20000))
    names={c['action'] for c in result['candidates']}
    assert 'price_plus_5pct' not in names
    assert 'capacity_plus_25pct' not in names
    assert 'marketing_plus_20pct' not in names
