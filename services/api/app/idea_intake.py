"""Conservative offline numeric extraction from explicit founder words only.

This helper never estimates demand, actual costs or external market facts.
"""
from __future__ import annotations

import re

from .models import BusinessCase

_NUMBER = r'(?P<amount>\d+(?:,\d{3})*(?:\.\d+)?)'
_MONEY = r'(?:₹\s*|rs\.?\s*|inr\s*)?'
_RULES = {
    'daily_orders': [
        rf'\b{_NUMBER}\s+(?:paid\s+)?(?:coffees?|orders?|sales?|transactions?)\s*(?:/|per\s+|a\s+|each\s+)?(?:day|daily)\b',
        rf'\b(?:daily\s+orders?|orders?\s+per\s+day)\s*(?:of|is|:|=)?\s*{_NUMBER}\b',
    ],
    'price': [rf'\b(?:selling\s+)?price\s*(?:is|of|at|:|=)?\s*{_MONEY}{_NUMBER}\b',
              rf'\b(?:sell|selling)\s+(?:\w+\s+){{0,5}}?for\s+{_MONEY}{_NUMBER}\b'],
    'variable_cost': [rf'\b(?:variable|ingredient|supplier|unit)\s+cost\s*(?:is|of|:|=)?\s*{_MONEY}{_NUMBER}\b'],
    'fixed_cost': [rf'\b(?:fixed|monthly\s+fixed)\s+costs?\s*(?:is|are|of|:|=)?\s*{_MONEY}{_NUMBER}\b'],
    'marketing': [rf'\bmarketing\s*(?:budget|spend|cost)?\s*(?:is|of|:|=)?\s*{_MONEY}{_NUMBER}\b'],
    'capital': [rf'\b(?:available|initial|startup)?\s*capital\s*(?:is|of|:|=)?\s*{_MONEY}{_NUMBER}\b'],
    'setup_cost': [rf'\b(?:setup|startup\s+setup)\s+costs?\s*(?:is|of|:|=)?\s*{_MONEY}{_NUMBER}\b'],
}
_REQUIRED = ('daily_orders', 'price', 'capital', 'setup_cost', 'variable_cost', 'fixed_cost', 'marketing')
_UNSUPPORTED = re.compile(r'\b(?:saas|subscription\s+(?:app|software)|enterprise\s+crm|subscription\s+platform)\b', re.I)


def explicit_idea_assumptions(description: str) -> dict:
    """Return only uniquely matched and Pydantic-range-valid founder suggestions."""
    values = {}
    ambiguous = []
    for field, expressions in _RULES.items():
        matches = []
        for expression in expressions:
            for match in re.finditer(expression, description, flags=re.I):
                try:
                    number = float(match.group('amount').replace(',', ''))
                except (ValueError, OverflowError):
                    continue
                constraint = BusinessCase.model_fields[field]
                if any(getattr(m, 'ge', None) is not None and number < m.ge or
                       getattr(m, 'gt', None) is not None and number <= m.gt or
                       getattr(m, 'le', None) is not None and number > m.le
                       for m in constraint.metadata):
                    continue
                matches.append((number, match.group(0)))
        distinct = {number for number, _ in matches}
        if len(distinct) > 1:
            ambiguous.append(field)
        elif len(distinct) == 1:
            value, quote = matches[0]
            values[field] = {'value': value, 'unit': 'orders/day' if field == 'daily_orders' else 'INR',
                             'source_type': 'founder_estimate', 'evidence_status': 'unverified',
                             'founder_text': quote}
    supported = _UNSUPPORTED.search(description) is None
    return {'editable_assumptions': values,
            'missing_numeric_inputs': [key for key in _REQUIRED if key not in values],
            'ambiguous_numeric_inputs': ambiguous,
            'supported_financial_archetype': supported,
            'numeric_extraction_mode': 'offline_explicit_founder_inputs',
            'numeric_extraction_note': 'Only explicit unverified founder inputs were extracted; confirm all values before applying. Missing numbers are not inferred.',
            'archetype_warning': '' if supported else 'This business appears outside the validated order-based single-location financial archetype; the Core forecast may be inappropriate.'}
