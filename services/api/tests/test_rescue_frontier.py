"""Rescue choices compare real paired shortfall outcomes against action cost."""
from app.decisions import rescue
from app.models import BusinessCase, Shock


def test_rescue_returns_non_dominated_candidate_subset():
    out = rescue(BusinessCase(), Shock(demand_drop=.25), runs=100, seed=13,
                 max_upfront_spend=10000, minimum_cash_target=0)
    candidates = out['candidates']
    frontier = out['pareto_frontier']
    assert frontier and len(frontier) <= len(candidates)
    assert out['search_scope'] == 'finite_prelaunch_candidate_catalog'
    assert all(item in candidates for item in frontier)
    def metrics(item):
        return (item['upfront_cost'],
                item['paired']['changed_cash_shortfall_frequency'],
                -item['forecast_closing_cash'])
    for x in frontier:
        for y in candidates:
            a, b = metrics(x), metrics(y)
            assert not (all(v <= w for v, w in zip(b, a)) and b != a)


def test_rescue_zero_spend_does_not_include_paid_actions():
    out = rescue(BusinessCase(), Shock(demand_drop=.25), runs=100,
                 max_upfront_spend=0)
    assert all(x['upfront_cost'] == 0 for x in out['candidates'])
    assert all(x['upfront_cost'] == 0 for x in out['pareto_frontier'])
