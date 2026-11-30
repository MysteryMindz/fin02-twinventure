"""Bounded, paired operational decisions and reproducible receipts."""
from itertools import product
from pydantic import BaseModel, Field, model_validator, ConfigDict
from .operations_simulation import OperationsSimulation, simulate_operations
from .models import Shock
from .proof import digest

class OperationalSearch(BaseModel):
    plan: OperationsSimulation
    max_demand_drop: float = Field(default=.4, ge=0, le=.95)
    max_supply_increase: float = Field(default=.3, ge=0, le=3)
    max_competitor_pressure: float = Field(default=.3, ge=0, le=.95)
    shock_budget: float = Field(default=1.5, ge=0, le=3)
    max_upfront_spend: float = Field(default=25000, ge=0, le=1e9)
    max_shortfall_frequency: float = Field(default=.1, ge=0, le=1)
    @model_validator(mode='after')
    def bounded(self):
        if self.plan.runs*self.plan.case.months*27>2_700_000:
            raise ValueError('Search limit: 100,000 path-months per candidate')
        return self

def attack_operations(req):
    p=req.plan; candidates=[]
    for a,b,c in product((0,.5,1),repeat=3):
        if a+b+c>req.shock_budget: continue
        shock=Shock(demand_drop=a*req.max_demand_drop,supply_increase=b*req.max_supply_increase,competitor_pressure=c*req.max_competitor_pressure,start_month=p.shock.start_month,duration_months=p.shock.duration_months,marketing_change=p.shock.marketing_change)
        trial=p.model_copy(update={'shock':shock})
        s=simulate_operations(trial)['summary']
        candidates.append({'shock':shock.model_dump(),'summary':s})
    worst=min(candidates,key=lambda x:(-x['summary']['cash_shortfall_frequency'],x['summary']['minimum_cash']['p10']))
    return {'worst':worst,'evaluated':len(candidates),'seed':p.seed,'runs':p.runs,'limitations':'Finite grid; common random numbers; not a global optimum. Shock replaces existing demand, supply and competitor shocks.'}

def rescue_operations(req):
    p=req.plan; c=p.case; candidates=[]
    # All changes are explicit pre-launch counterfactuals, not guaranteed supplier terms.
    for name,updates,spend in [('unchanged',{},0),('smaller orders',{'reorder_quantity_units':p.reorder_quantity_units*.75},0),('larger orders',{'reorder_quantity_units':min(p.maximum_storage_units,p.reorder_quantity_units*1.25)},0),('earlier reorder',{'reorder_point_units':min(p.maximum_storage_units,p.reorder_point_units*1.5)},0),('faster supplier',{'supplier_lead_months':max(0,p.supplier_lead_months-1)},5000),('faster collections',{'customer_collection_delay_months':max(0,p.customer_collection_delay_months-1)},5000),('supplier credit',{'supplier_credit_months':min(12,p.supplier_credit_months+1)},5000)]:
        if spend>req.max_upfront_spend: continue
        trial=OperationsSimulation.model_validate({**p.model_dump(),**updates,'case':{**c.model_dump(),'setup_cost':c.setup_cost+spend}})
        s=simulate_operations(trial)['summary']
        candidates.append({'action':name,'changes':updates,'assumed_upfront_cost':spend,'summary':s,'feasible':s['cash_shortfall_frequency']<=req.max_shortfall_frequency})
    def metrics(x):return (x['summary']['cash_shortfall_frequency'],x['assumed_upfront_cost'],-x['summary']['closing_cash']['p50'])
    frontier=[x for x in candidates if not any(all(a<=b for a,b in zip(metrics(y),metrics(x))) and metrics(y)!=metrics(x) for y in candidates)]
    feasible=[x for x in candidates if x['feasible']]
    return {'candidates':candidates,'pareto_frontier':frontier,'recommended':min(feasible,key=metrics) if feasible else None,'limitations':'Pre-launch alternatives only; costs illustrative, supplier/customer terms require validation. No guaranteed rescue.'}

def operational_proof(p):
    result=simulate_operations(p)
    body={'proof_version':'operations-1','model_version':result['model_version'],'input':p.model_dump(mode='json'),'result':result}
    return {**body,'digest_sha256':digest(body)}

def verify_operational_proof(cert):
    body={k:v for k,v in cert.items() if k!='digest_sha256'}
    if digest(body)!=cert.get('digest_sha256'):return {'valid':False,'reason':'Digest mismatch'}
    if body.get('model_version')!='operations-0.1.0':return {'valid':False,'reason':'Unsupported model version'}
    actual=operational_proof(OperationsSimulation.model_validate(body['input']))
    return {'valid':actual['digest_sha256']==cert['digest_sha256'],'reason':'Recomputed operational model'}


class TimedRescueRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    plan: OperationsSimulation
    activation_month: int = Field(default=1, ge=1, le=60)
    lead_time_months: int = Field(default=0, ge=0, le=12)
    max_upfront_spend: float = Field(default=25000, ge=0, le=1e9)
    max_shortfall_frequency: float = Field(default=.1, ge=0, le=1)
    minimum_cash_target: float = Field(default=0, ge=-1e10, le=1e11)

    @model_validator(mode='after')
    def valid_activation(self):
        if self.activation_month > self.plan.case.months:
            raise ValueError('Intervention activation month exceeds simulation horizon')
        if self.plan.runs*self.plan.case.months*11 > 3_200_000:
            raise ValueError('Timed rescue workload exceeds 3,200,000 path-months across paired scenarios')
        return self


def rescue_timed_operations(req: TimedRescueRequest) -> dict:
    """Finite, explicitly assumed actions with common pathwise stochastic draws."""
    import numpy as np
    p=req.plan
    catalog=[
        ('unchanged', {}, 0, 'No intervention'),
        ('price_plus_5pct', {'price_multiplier':1.05}, 0, 'Price response relies on founder-assumed elasticity'),
        ('marketing_minus_20pct', {'marketing_multiplier':.8}, 0, 'Lower spend changes modeled awareness; not an empirical causal estimate'),
        ('marketing_plus_20pct', {'marketing_multiplier':1.2}, 0, 'Extra recurring marketing spend with assumed response'),
        ('reduce_fixed_10pct', {'fixed_cost_discount':.10}, 5000, 'Only if a verified cost renegotiation exists'),
        ('reduce_unit_cost_10pct', {'variable_cost_discount':.10}, 8000, 'Requires a real supplier quote; applies to modeled COGS'),
        ('capacity_plus_25pct', {'capacity_multiplier':1.25}, 18000, 'Equipment throughput only, staff and stock still constrain sales'),
        ('supplier_lead_minus_one', {'supplier_lead_reduction':1}, 5000, 'Requires supplier lead-time agreement'),
        ('collection_delay_minus_one', {'collection_delay_reduction':1}, 5000, 'Requires actual customer payment terms'),
        ('earlier_reorder', {'reorder_point_multiplier':1.5}, 1500, 'Requires reorder policy and stock funding'),
    ]
    base=simulate_operations(p,return_paths=True)
    def pct(a):return {'p10':round(float(np.percentile(a,10)),2),'p50':round(float(np.percentile(a,50)),2),'p90':round(float(np.percentile(a,90)),2)}
    candidates=[]
    for label,updates,spend,warning in catalog:
        if spend>req.max_upfront_spend:continue
        if 'price_multiplier' in updates and p.case.price*updates['price_multiplier']>1e8:continue
        if 'capacity_multiplier' in updates and p.case.capacity_per_day*updates['capacity_multiplier']>1e7:continue
        if 'marketing_multiplier' in updates and p.case.marketing*updates['marketing_multiplier']>1e10:continue
        if label=='supplier_lead_minus_one' and p.supplier_lead_months==0:continue
        if label=='collection_delay_minus_one' and p.customer_collection_delay_months==0:continue
        if label=='earlier_reorder' and p.reorder_point_units>=p.maximum_storage_units:continue
        policy={'activation_month':req.activation_month,'lead_time_months':req.lead_time_months,
                'upfront_spend':spend,**updates}
        s=simulate_operations(p,policy=policy,return_paths=True)
        delta=s['_path_closing_cash']-base['_path_closing_cash']
        path_months=s['_path_monthly_cash']-base['_path_monthly_cash']
        viable=(s['summary']['cash_shortfall_frequency']<=req.max_shortfall_frequency
                and s['summary']['minimum_cash']['p10']>=req.minimum_cash_target)
        candidates.append({'action':label,'changes':updates,'assumed_upfront_cost':spend,
                           'activation_month':req.activation_month,
                           'lead_time_months':req.lead_time_months,
                           'effective_benefit_month':req.activation_month+req.lead_time_months,
                           'assumptions':warning,
                           'summary':s['summary'],'feasible':bool(viable),
                           'monthly_cash_delta_p50':[round(float(np.median(path_months[:,i])),2) for i in range(p.case.months)],
                           'paired':{'seed':p.seed,'runs':p.runs,'delta_closing_cash':pct(delta),
                                     'mean_improvement':round(float(np.mean(delta)),2),
                                     'identical_model_zero_delta':bool(np.all(delta==0))}})
    def metrics(item):
        return (item['summary']['cash_shortfall_frequency'],
                item['assumed_upfront_cost'],-item['summary']['closing_cash']['p50'])
    frontier=[x for x in candidates if not any(
        all(a<=b for a,b in zip(metrics(y),metrics(x))) and metrics(y)!=metrics(x)
        for y in candidates)]
    feasible=[x for x in candidates if x['feasible']]
    return {'model_version':'timed-operations-1.1.0','seed':p.seed,'runs':p.runs,
            'baseline':base['summary'],'activation_month':req.activation_month,
            'lead_time_months':req.lead_time_months,
            'evaluated':len(candidates),'max_upfront_spend':req.max_upfront_spend,
            'candidates':candidates,'pareto_frontier':frontier,
            'recommended':min(feasible,key=metrics) if feasible else None,
            'status':'feasible_candidate_found' if feasible else 'no_feasible_rescue_within_actions_and_budget',
            'objectives':['minimize modeled cash shortfall frequency','minimize illustrative upfront cost',
                          'maximize modeled median closing cash'],
            'limitations':'Finite assumed intervention catalog; the founder-entered lead time delays benefits while illustrative one-time spending is charged at commitment. Month-level timing and lead assumptions are unverified. Shared random paths, but no real supply contracts or calibrated startup forecasts.'}
