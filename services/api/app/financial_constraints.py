"""Audited bounded inverse decisions on existing monthly finance kernel.

Synthetically feasible means only feasible under supplied assumptions, never
observed demand or a verified rent renegotiation / available funding offer.
"""
import math
from typing import Literal
from pydantic import BaseModel, Field, model_validator, ConfigDict
from .models import BusinessCase, Shock
from .engine import monthly_forecast
from .decisions import reverse


class ConstraintSolveRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)
    target: Literal['maximum_fixed_cost', 'minimum_added_capital', 'minimum_daily_demand']
    target_minimum_cash: float = Field(default=0, ge=-1e10, le=1e11)
    target_closing_cash: float = Field(default=0, ge=-1e10, le=1e11)
    by_month: int = Field(default=12, ge=1, le=60)

    @model_validator(mode='after')
    def check_horizon(self):
        if self.target == 'minimum_daily_demand' and self.by_month > self.case.months:
            raise ValueError('Target month exceeds case forecast horizon')
        return self


def solve_financial_constraint(req: ConstraintSolveRequest) -> dict:
    c, shock = req.case, req.shock
    target = req.target_minimum_cash
    if req.target == 'minimum_daily_demand':
        out = reverse(c, shock, req.target_closing_cash, req.by_month)
        if not out['feasible']:
            return {'feasible': False, 'target': req.target, 'value': None,
                    'reason': out['reason'], 'original_solver': out}
        daily = out['minimum_modeled_daily_demand']
        recomputed = monthly_forecast(c.model_copy(update={'daily_orders':daily}),shock)['monthly'][req.by_month-1]['closing_cash']
        return {'feasible': recomputed >= req.target_closing_cash,
                'target': req.target, 'value': daily, 'units':'daily_orders',
                'verified_cash': recomputed, 'residual_cash':round(recomputed-req.target_closing_cash,2),
                'original_solver':out, 'scope':'Assumed demand, not evidenced sales'}
    if req.target == 'minimum_added_capital':
        baseline = monthly_forecast(c,shock)
        gap = max(0.0,target-baseline['summary']['minimum_cash'])
        # Upward cents and a domain maximum: no invented unbounded financing.
        additional = math.ceil((gap-1e-8)*100)/100
        if c.capital + additional > 1e11:
            return {'feasible':False,'target':req.target,'value':None,
                    'reason':'Required additional capital exceeds BusinessCase maximum'}
        check = monthly_forecast(c.model_copy(update={'capital':c.capital+additional}),shock)
        verified = check['summary']['minimum_cash']
        return {'feasible':verified>=target,'target':req.target,'value':additional,
                'units':'INR starting capital added','verified_cash':verified,
                'residual_cash':round(verified-target,2),
                'scope':'Funding need is computed, not evidence financing exists'}
    # Changing monthly fixed cost by INR 1 changes closing cash by -month INR.
    # Solve each monthly cash guardrail; start-of-operation cash is unaffected.
    zero = monthly_forecast(c.model_copy(update={'fixed_cost':0}),shock)
    if zero['after_setup_cash'] < target:
        return {'feasible':False,'target':req.target,'value':None,
                'reason':'Initial cash is below required threshold; rent reduction cannot fix it'}
    allowance = min((r['closing_cash']-target)/r['month'] for r in zero['monthly'])
    if allowance < 0:
        return {'feasible':False,'target':req.target,'value':None,
                'reason':'Even zero monthly fixed expense cannot meet the minimum cash target'}
    candidate = min(1e10,math.floor((allowance+1e-8)*100)/100)
    check = monthly_forecast(c.model_copy(update={'fixed_cost':candidate}),shock)
    verified = check['summary']['minimum_cash']
    if verified < target and candidate >= .01:
        candidate = round(candidate-.01,2)
        verified = monthly_forecast(c.model_copy(update={'fixed_cost':candidate}),shock)['summary']['minimum_cash']
    return {'feasible':verified>=target,'target':req.target,'value':candidate,
            'units':'INR monthly total fixed costs', 'verified_cash':verified,
            'residual_cash':round(verified-target,2),
            'scope':'Existing fixed cost is a total; rent is not separately modeled'}
