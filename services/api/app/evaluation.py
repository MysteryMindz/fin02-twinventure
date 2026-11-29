"""Deterministic PS-FIN-02 control-coverage smoke evaluation.

This is independent fixture-based code coverage, not market performance research.
"""
from __future__ import annotations

from .engine import monthly_forecast
from .models import BusinessCase


def six_input_matrix() -> list[dict]:
    baseline = BusinessCase()
    before = monthly_forecast(baseline)
    probes = (
        ('daily_orders', 45, 'lower founder demand'),
        ('price', 130, 'higher selling price'),
        ('marketing', 20000, 'larger monthly marketing spend'),
        ('variable_cost', 60, 'higher unit supplier cost'),
        ('competitor_multiplier', .8, 'stronger competing alternatives'),
        ('capital', 500000, 'higher available startup capital'),
    )
    checks = []
    for field, value, label in probes:
        proposed = BusinessCase.model_validate({**baseline.model_dump(mode='json'), field: value})
        after = monthly_forecast(proposed)
        previous_cash = before['summary']['closing_cash']
        new_cash = after['summary']['closing_cash']
        expected_direction = 1 if field in ('price', 'capital') else -1
        changed_correctly = (new_cash - previous_cash) * expected_direction > 0
        if field == 'capital':
            changed_correctly = (new_cash - previous_cash == value - baseline.capital and
                                 after['summary']['total_operating_profit'] == before['summary']['total_operating_profit'])
        if field == 'marketing':
            changed_correctly = changed_correctly and after['monthly'][0]['marketing'] == value
        if field == 'variable_cost':
            changed_correctly = changed_correctly and (after['monthly'][0]['variable_costs'] >
                                                      before['monthly'][0]['variable_costs'])
        checks.append({'driver': field, 'change_description': label,
                       'baseline_inputs': baseline.model_dump(mode='json'),
                       'changed_inputs': proposed.model_dump(mode='json'),
                       'measured_response': 'closing_cash', 'before': previous_cash,
                       'after': new_cash, 'change': round(new_cash - previous_cash, 2),
                       'pass': changed_correctly})
    return checks
