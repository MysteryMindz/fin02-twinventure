"""Decision-priority probes must stay inside the canonical case schema."""

from app.decisions import priorities
from app.main import PriorityRequest, evidence_priority
from app.models import AssumptionSource, BusinessCase
from pydantic import ValidationError
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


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


def test_configured_uncertainty_changes_tested_range_and_priority():
    case = BusinessCase()
    default = {x['assumption']: x for x in priorities(case)['priorities']}['daily_orders']
    wide = {x['assumption']: x for x in priorities(case, uncertainty_widths={
        'daily_orders': 0.8
    })['priorities']}['daily_orders']
    assert wide['tested_values'] != default['tested_values']
    assert wide['priority_heuristic'] != default['priority_heuristic']
    assert wide['uncertainty_relative_width'] == 0.8


def test_uncertainty_api_rejects_unknown_nonfinite_negative_and_out_of_range():
    base = {'case': BusinessCase().model_dump()}
    for widths in ({'unknown': .2}, {'daily_orders': -0.1}, {'daily_orders': 1.01}):
        assert client.post('/api/v1/evidence/priorities', json={**base, 'uncertainty_widths': widths}).status_code == 422
    # Send a nonfinite marker as a string; JSON has no portable numeric NaN representation.
    response = client.post('/api/v1/evidence/priorities', content=(
        '{"case":' + __import__('json').dumps(base['case']) +
        ',"uncertainty_widths":{"daily_orders":"NaN"}}'
    ), headers={'content-type': 'application/json'})
    assert response.status_code == 422


def test_uncertainty_probes_are_schema_clamped_at_assumption_limits():
    case = BusinessCase(daily_orders=0, price_elasticity=6, marketing_strength=3)
    ranked = {x['assumption']: x for x in priorities(case, uncertainty_widths={
        'daily_orders': 1, 'price_elasticity': 1, 'marketing_strength': 1
    })['priorities']}
    assert ranked['daily_orders']['tested_values'][0] == 0
    assert ranked['price_elasticity']['tested_values'][1] == 6
    assert ranked['marketing_strength']['tested_values'][1] <= BusinessCase.model_fields['marketing_strength'].metadata[1].le


def test_zero_percent_uncertainty_probes_only_the_current_value():
    case = BusinessCase(daily_orders=0)
    ranked = {x['assumption']: x for x in priorities(case, uncertainty_widths={
        'daily_orders': 0
    })['priorities']}
    assert ranked['daily_orders']['tested_values'] == [0, 0]


def test_omitted_uncertainty_preserves_legacy_priority_payload():
    case = BusinessCase()
    assert evidence_priority(PriorityRequest(case=case)) == priorities(case)
    assert evidence_priority(PriorityRequest(case=case, uncertainty_widths={})) == priorities(case)


def test_custom_mapping_covers_six_fields_without_mutating_case_or_costs():
    case = BusinessCase()
    original_case = case.model_dump(mode='json')
    costs = {'daily_orders': 1200}
    original_costs = costs.copy()
    widths = {field: 0.1 for field in ('daily_orders', 'price_elasticity', 'variable_cost',
              'fixed_cost', 'competitor_multiplier', 'marketing_strength')}
    result = priorities(case, costs, uncertainty_widths=widths)
    assert {row['assumption'] for row in result['priorities']} == set(widths)
    assert all(row['uncertainty_relative_width'] == .1 for row in result['priorities'])
    assert case.model_dump(mode='json') == original_case
    assert costs == original_costs
