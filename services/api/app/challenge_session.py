"""Replayable, bounded judge challenges over the Core financial model."""
from __future__ import annotations

import random
from copy import deepcopy

from pydantic import BaseModel, Field, ValidationError, model_validator

from .decisions import attack, autopsy, rescue, reverse, ExperimentCosts
from .engine import monthly_forecast
from .models import AttackRequest, BusinessCase, MODEL_VERSION, Shock
from .proof import digest
from .validation import missions as validation_missions

DECISION_CONTRACT_VERSION = 'decision-1.1.0'


class ChallengeRequest(AttackRequest):
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    runs: int = Field(default=300, ge=100, le=2000)
    target_cash: float = Field(default=0, ge=-1e9, le=1e10)
    max_upfront_spend: float = Field(default=25000, ge=0, le=1e9)
    experiment_costs: ExperimentCosts = Field(default_factory=dict)

    @model_validator(mode='after')
    def bounded_work(self):
        if self.runs * self.case.months > 400_000:
            raise ValueError('Judge challenge limit: at most 400,000 path-months per rescue candidate')
        return self


class SurpriseRequest(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)


def surprise(req: SurpriseRequest) -> dict:
    rng = random.Random(req.seed)
    return ChallengeRequest(
        case=req.case, seed=req.seed, runs=300,
        max_demand_drop=round(rng.uniform(.15, .6), 3),
        max_competitor_pressure=round(rng.uniform(.05, .4), 3),
        max_supply_increase=round(rng.uniform(.1, .6), 3),
        shock_budget=round(rng.uniform(.5, 1.5), 3),
        grid_steps=5,
        target_cash=0,
        max_upfront_spend=25000,
    ).model_dump(mode='json')


def calculate_challenge(req: ChallengeRequest) -> dict:
    adversarial = attack(req.case, req.max_demand_drop, req.max_competitor_pressure,
                         req.max_supply_increase, req.shock_budget, req.grid_steps)
    shock = Shock.model_validate(adversarial['worst_feasible_shock'])
    baseline = monthly_forecast(req.case)['summary']
    challenged = monthly_forecast(req.case, shock)['summary']
    autopsy_result = autopsy(req.case, shock)
    reverse_result = reverse(req.case, shock, req.target_cash, req.case.months)
    rescue_result = rescue(req.case, shock, req.seed, req.runs, req.max_upfront_spend,
                           req.target_cash)
    mission_result = validation_missions(req.case, req.experiment_costs)
    steps = [
        {'event': 'case_validated', 'detail': 'Typed founder inputs and search bounds accepted'},
        {'event': 'bounded_attack', 'detail': adversarial['status']},
        {'event': 'autopsy', 'detail': 'Computed shocked financial path'},
        {'event': 'reverse_solve', 'detail': 'feasible' if reverse_result['feasible'] else 'infeasible'},
        {'event': 'rescue_search', 'detail': rescue_result['status']},
        {'event': 'validation_missions', 'detail': f"{len(mission_result['missions'])} proposed; none executed"},
    ]
    body = {'model_version': MODEL_VERSION,
            'decision_contract_version': DECISION_CONTRACT_VERSION,
            'case_fingerprint_sha256': digest(req.case.model_dump(mode='json')),
            'controls': req.model_dump(mode='json'),
            'attack': adversarial, 'autopsy': autopsy_result, 'baseline': baseline,
            'challenged': challenged, 'reverse': reverse_result, 'rescue': rescue_result,
            'missions': mission_result,
            'event_log': steps,
            'limitations': 'Finite-grid model challenge; no real-world probability, supplier quote or guaranteed rescue.'}
    return {**body, 'digest_sha256': digest(body)}


def verify_challenge(record: dict) -> dict:
    if not isinstance(record, dict) or not isinstance(record.get('result'), dict):
        return {'valid': False, 'reason': 'Malformed saved challenge record'}
    stored = record['result']
    controls = record.get('controls')
    if not isinstance(controls, dict) or not isinstance(stored.get('controls'), dict):
        return {'valid': False, 'reason': 'Missing or malformed saved challenge controls'}
    body = {k: v for k, v in stored.items() if k != 'digest_sha256'}
    if digest(body) != stored.get('digest_sha256'):
        return {'valid': False, 'reason': 'Saved result digest mismatch'}
    if body.get('model_version') != MODEL_VERSION:
        return {'valid': False, 'reason': 'Different model version; replay unavailable'}
    if body.get('decision_contract_version') not in (None, DECISION_CONTRACT_VERSION):
        return {'valid': False, 'reason': 'Different decision contract version; replay unavailable'}
    if digest(controls) != digest(stored['controls']):
        return {'valid': False, 'reason': 'Saved challenge controls do not match evaluated snapshot'}
    try:
        validated = ChallengeRequest.model_validate(controls)
    except (ValidationError, TypeError, ValueError):
        return {'valid': False, 'reason': 'Invalid saved challenge controls'}
    fresh = calculate_challenge(validated)
    if 'experiment_costs' not in controls:
        # Prior Core challenge receipts predate budget controls and mission metadata.
        fresh = deepcopy(fresh)
        fresh['controls'].pop('experiment_costs', None)
        fresh.pop('case_fingerprint_sha256', None)
        fresh.pop('decision_contract_version', None)
        # Historical priority ranking did not apply per-source planning weights.
        fresh['missions'] = validation_missions(validated.case, honor_source_records=False)
        for mission in fresh['missions']['missions']:
            for extra in ('model_assumption_to_update', 'execution_status',
                          'external_verification', 'source_basis'):
                mission.pop(extra, None)
        fresh['digest_sha256'] = digest({k: v for k, v in fresh.items() if k != 'digest_sha256'})
    match = fresh['digest_sha256'] == stored['digest_sha256']
    return {'valid': match, 'digest_sha256': stored['digest_sha256'],
            'reason': 'Exact recomputation' if match else 'Replay result differs'}
