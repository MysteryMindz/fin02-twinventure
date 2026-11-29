"""Bounded, paired operational decisions and reproducible receipts."""
from itertools import product
from pydantic import BaseModel, Field, model_validator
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
