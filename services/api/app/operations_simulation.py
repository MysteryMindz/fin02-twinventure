"""Seeded inventory and settlement simulation; independent versioned model."""
import numpy as np
from pydantic import Field, model_validator
from .working_capital import WorkingCapitalPlan
from .engine import demand_factor, month_parameters

class OperationsSimulation(WorkingCapitalPlan):
    seed: int = Field(default=42, ge=0, le=2**32-1)
    runs: int = Field(default=10000, ge=100, le=20000)

    @model_validator(mode='after')
    def workload(self):
        if self.runs*self.case.months > 400000:
            raise ValueError('Maximum 400,000 path-months')
        return self

def simulate_operations(p: OperationsSimulation, *, policy: dict | None = None, return_paths: bool = False):
    c=p.case; n=p.runs; h=c.months
    rng=np.random.default_rng(p.seed)
    macro=rng.normal(size=(n,1)); dz=rng.normal(size=(n,h)); cz=rng.normal(size=(n,h))
    dm=np.exp(-.10*macro-c.demand_volatility*dz-(.10**2+c.demand_volatility**2)/2)
    cm=np.exp(.055*macro+c.cost_volatility*cz-(.055**2+c.cost_volatility**2)/2)
    inventory=np.full(n,p.initial_inventory_units,dtype=float)
    cash=np.full(n,c.capital-c.setup_cost-(0 if p.inventory_already_in_setup_cost else p.initial_inventory_units*c.variable_cost)+p.loan_drawdown,dtype=float)
    minimum=cash.copy(); debt=p.loan_drawdown
    arrivals=np.zeros((h+14,n)); receipts=np.zeros_like(arrivals); payments=np.zeros_like(arrivals)
    stockout=np.zeros(n,dtype=bool); lost=np.zeros(n); rows=[]; path_cash=[]
    cap=min(c.capacity_per_day,c.staff_capacity_per_day)*c.operating_days
    def q(a): return dict(zip(('p10','p50','p90'),[round(float(x),2) for x in np.percentile(a,[10,50,90])]))
    for i in range(h):
        inventory+=arrivals[i]
        marketing,ds,v,_=month_parameters(c,p.shock,i+1)
        active=policy is not None and i+1>=policy['activation_month']+policy.get('lead_time_months',0)
        price=c.price*(policy.get('price_multiplier',1) if active else 1)
        marketing*=policy.get('marketing_multiplier',1) if active else 1
        effective_cost_discount=policy.get('variable_cost_discount',0) if active else 0
        effective_capacity_multiplier=policy.get('capacity_multiplier',1) if active else 1
        fixed_discount=policy.get('fixed_cost_discount',0) if active else 0
        demand=max(0,c.daily_orders*c.operating_days*demand_factor(c,price,marketing)*c.competitor_multiplier*ds*(1+c.monthly_growth)**i)*dm[:,i]
        cost=v*(1-effective_cost_discount)*cm[:,i]
        effective_cap=min(c.capacity_per_day*effective_capacity_multiplier,c.staff_capacity_per_day)*c.operating_days
        potential=np.minimum(demand,min(effective_cap,c.stock_limit_per_month))
        orders=np.minimum(potential,inventory); stockout|=orders+1e-9<potential; lost+=demand-orders
        inventory-=orders
        collection_delay=max(0,p.customer_collection_delay_months-(policy.get('collection_delay_reduction',0) if active else 0))
        receipts[i+collection_delay]+=orders*price
        transit=arrivals[i+1:].sum(axis=0)
        reorder_point=min(p.maximum_storage_units,p.reorder_point_units*(policy.get('reorder_point_multiplier',1) if active else 1))
        purchase=np.where(inventory<reorder_point,np.minimum(p.reorder_quantity_units,np.maximum(0,p.maximum_storage_units-inventory-transit)),0)
        lead=max(0,p.supplier_lead_months-(policy.get('supplier_lead_reduction',0) if active else 0))
        arrivals[i+1+lead]+=purchase
        payments[i+p.supplier_credit_months]+=purchase*cost
        principal=min(debt,p.monthly_principal_payment)
        fixed=c.fixed_cost*(1-fixed_discount)
        intervention_spend=policy.get('upfront_spend',0) if policy and i+1==policy['activation_month'] else 0
        cash+=receipts[i]-payments[i]-fixed-marketing-debt*p.monthly_loan_interest_rate-principal-intervention_spend
        debt-=principal; minimum=np.minimum(minimum,cash)
        if return_paths: path_cash.append(cash.copy())
        rows.append({'month':i+1,'cash':q(cash),'orders':q(orders),'inventory':q(inventory),'operating_profit':q(orders*(price-cost)-fixed-marketing)})
    result = {'model_version':'operations-0.1.0','seed':p.seed,'runs':n,'monthly':rows,'summary':{'closing_cash':q(cash),'minimum_cash':q(minimum),'cash_shortfall_frequency':float(np.mean(minimum<0)),'inventory_bottleneck_frequency':float(np.mean(stockout)),'lost_orders':q(lost),'uncollected_revenue':q(receipts[h:].sum(axis=0)),'unpaid_purchases':q(payments[h:].sum(axis=0))},'disclaimer':'Conditional model frequencies, not calibrated predictions. Monthly settlement; COGS uses month-of-sale cost proxy. Separate from original proof model.'}
    if return_paths:
        result['_path_closing_cash']=cash.copy()
        result['_path_minimum_cash']=minimum.copy()
        result['_path_monthly_cash']=np.stack(path_cash,axis=1)
    return result
