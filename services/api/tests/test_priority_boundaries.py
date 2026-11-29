"""Decision-priority probes must stay inside the canonical case schema."""

from app.decisions import priorities
from app.models import AssumptionSource, BusinessCase


def test_priority_sensitivity_respects_parameter_bounds():
    case = BusinessCase(competitor_multiplier=2, price_elasticity=6, marketing_strength=3)
    ranked = {entry['assumption']: entry for entry in priorities(case)['priorities']}
    for field in ('competitor_multiplier', 'price_elasticity', 'marketing_strength'):
        low, high = ranked[field]['tested_values']
        upper_bound = BusinessCase.model_fields[field].metadata[1].le
        assert 0 <= low <= high <= upper_bound


def test_priority_probes_at_zero_remain_nonnegative():
    case = BusinessCase(daily_orders=0, variable_cost=0, fixed_cost=0, marketing_strength=0)
    ranked = priorities(case)['priorities']
    assert all(item['tested_values'][0] >= 0 for item in ranked)


def test_reported_evidence_reduces_retesting_priority_without_authenticating_source():
    base = BusinessCase()
    source = AssumptionSource(basis='reported_observation', value=base.daily_orders,
                              source_title='Founder-provided pilot log', source_digest_sha256='a' * 64,
                              method='Founder-supplied order counts; not independently verified')
    reported = base.model_copy(update={'assumption_sources': {'daily_orders': source}})
    original = {x['assumption']: x for x in priorities(base)['priorities']}['daily_orders']
    updated = {x['assumption']: x for x in priorities(reported)['priorities']}['daily_orders']
    assert updated['priority_heuristic'] < original['priority_heuristic']
    assert updated['source_basis'] == 'reported_observation'
    assert updated['externally_verified'] is False
    assert updated['experiment']
