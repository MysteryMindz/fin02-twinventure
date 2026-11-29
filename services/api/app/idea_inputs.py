"""Extract explicitly typed founder numbers; never estimate market figures.

This deterministic parser is separate from optional LLM hypotheses. Only
recognizable, unit-anchored quantities appear and all remain unverified.
"""
from __future__ import annotations

import re
from .models import BusinessCase

_AMOUNT=r'(?P<amount>[0-9][0-9,]*(?:\.[0-9]+)?)\s*(?P<unit>lakhs?|lacs?|crores?|k)?'
_CUR=r'(?:₹|rs\.?|inr)?\s*'
_PATTERNS={
    'capital':r'\b(?:startup\s+)?(?:budget|capital)\s*(?:is|of|:|=)?\s*'+_CUR+_AMOUNT,
    'setup_cost':r'\b(?:setup\s+cost|initial\s+setup|setup\s+spend)\s*(?:is|of|:|=)?\s*'+_CUR+_AMOUNT,
    'price':r'\b(?:selling\s+)?price\s*(?:is|of|:|=)?\s*'+_CUR+_AMOUNT,
    'variable_cost':r'\b(?:variable\s+cost|unit\s+cost|supply\s+cost)\s*(?:is|of|:|=)?\s*'+_CUR+_AMOUNT,
    'daily_orders':r'(?P<amount>[0-9][0-9,]*(?:\.[0-9]+)?)\s*(?:orders|paid\s+sales)\s*(?:per|/)\s*day\b',
}


def extract_explicit_numbers(description: str) -> dict[str, float]:
    out={}
    for field,pattern in _PATTERNS.items():
        match=re.search(pattern,description,re.IGNORECASE)
        if match is None:
            continue
        raw=match.group('amount').replace(',','')
        try:
            value=float(raw)
        except ValueError:
            continue
        unit=(match.groupdict().get('unit') or '').lower()
        multiplier=10_000_000 if unit.startswith('crore') else 100_000 if unit.startswith(('lakh','lac')) else 1000 if unit=='k' else 1
        value*=multiplier
        spec=BusinessCase.model_fields[field]
        if not value or not value < float('inf'):
            continue
        invalid=False
        for restriction in spec.metadata:
            if hasattr(restriction,'ge') and restriction.ge is not None and value<restriction.ge:invalid=True
            if hasattr(restriction,'gt') and restriction.gt is not None and value<=restriction.gt:invalid=True
            if hasattr(restriction,'le') and restriction.le is not None and value>restriction.le:invalid=True
            if hasattr(restriction,'lt') and restriction.lt is not None and value>=restriction.lt:invalid=True
        if not invalid:
            out[field]=int(value) if value.is_integer() else round(value,3)
    return out
