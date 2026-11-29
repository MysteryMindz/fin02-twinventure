"""Founder-entered experiment outcomes; never automatic evidence verification."""
from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .models import BusinessCase
from .proof import digest
from .storage import list_validation_observations, save_validation_observation


Assumption = Literal[
    'daily_orders', 'price_elasticity', 'variable_cost', 'fixed_cost',
    'competitor_multiplier', 'marketing_strength',
]


class ObservationInput(BaseModel):
    model_config = ConfigDict(extra='forbid')

    case: BusinessCase
    assumption: Assumption
    metric: str = Field(min_length=3, max_length=100)
    observed_value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=50)
    sample_size: int = Field(ge=1, le=1_000_000)
    method: str = Field(min_length=10, max_length=500)
    source_type: Literal['synthetic', 'founder_estimate', 'reported_observation']
    source_note: str = Field(default='', max_length=500)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode='after')
    def check_provenance(self):
        if self.source_type == 'reported_observation':
            if not self.source_note.strip() or not self.start_date or not self.end_date:
                raise ValueError('Reported observations need a source note and start/end dates')
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError('End date must be on or after start date')
        if self.source_type == 'reported_observation' and (
                self.start_date > date.today() or self.end_date > date.today()):
            raise ValueError('Reported observations cannot be dated in the future')
        return self


class ObservationListRequest(BaseModel):
    case: BusinessCase


def create_observation(value: ObservationInput) -> dict:
    case_hash = digest(value.case.model_dump(mode='json'))
    data = value.model_dump(mode='json', exclude={'case'})
    data['case_hash'] = case_hash
    data['verification_status'] = {
        'synthetic': 'synthetic_fixture',
        'founder_estimate': 'unverified_founder_estimate',
        'reported_observation': 'unverified_user_report',
    }[value.source_type]
    data['limitations'] = 'User-entered record; no source authentication, representativeness check or automatic change to the financial model.'
    return save_validation_observation(case_hash, data)


def observations_for_case(value: ObservationListRequest) -> dict:
    case_hash = digest(value.case.model_dump(mode='json'))
    return {'case_hash': case_hash, 'observations': list_validation_observations(case_hash),
            'note': 'Records are user-entered. Pilot CSV import is a separate explicit model update.'}
