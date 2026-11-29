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

def simulate_operations(p: OperationsSimulation):
    c=p.case; n=p.runs; h=c.months
    rng=np.random.default_rng(p.seed)
    macro=rng.normal(size=(n,1)); dz=rng.normal(size=(n,h)); cz=rng.normal(size=(n,h))
    dm=np.exp(-.10*macro-c.demand_volatility*dz-(.10**2+c.demand_volatility**2)/2)
    cm=np.exp(.055*macro+c.cost_volatility*cz-(.055**2+c.cost_volatility**2)/2)
    inventory=np.full(n,p.initial_inventory_units,dtype=float)
    cash=np.full(n,c.capital-c.setup_cost-(0 if p.inventory_already_in_setup_cost else p.initial_inventory_units*c.variable_cost)+p.loan_drawdown,dtype=float)
    minimum=cash.copy(); debt=p.loan_drawdown
    arrivals=np.zeros((h+14,n)); receipts=np.zeros_like(arrivals); payments=np.zeros_like(arrivals)
    stockout=np.zeros(n,dtype=bool); lost=np.zeros(n); rows=[]
    cap=min(c.capacity_per_day,c.staff_capacity_per_day)*c.operating_days
    def q(a): return dict(zip(('p10','p50','p90'),[round(float(x),2) for x in np.percentile(a,[10,50,90])]))
    for i in range(h):
        inventory+=arrivals[i]
        marketing,ds,v,_=month_parameters(c,p.shock,i+1)
        demand=max(0,c.daily_orders*c.operating_days*demand_factor(c,c.price,marketing)*c.competitor_multiplier*ds*(1+c.monthly_growth)**i)*dm[:,i]
        cost=v*cm[:,i]
        potential=np.minimum(demand,min(cap,c.stock_limit_per_month))
        orders=np.minimum(potential,inventory); stockout|=orders+1e-9<potential; lost+=demand-orders
        inventory-=orders
        receipts[i+p.customer_collection_delay_months]+=orders*c.price
        transit=arrivals[i+1:].sum(axis=0)
        purchase=np.where(inventory<p.reorder_point_units,np.minimum(p.reorder_quantity_units,np.maximum(0,p.maximum_storage_units-inventory-transit)),0)
        arrivals[i+1+p.supplier_lead_months]+=purchase
        payments[i+p.supplier_credit_months]+=purchase*cost
        principal=min(debt,p.monthly_principal_payment)
        cash+=receipts[i]-payments[i]-c.fixed_cost-marketing-debt*p.monthly_loan_interest_rate-principal
        debt-=principal; minimum=np.minimum(minimum,cash)
        rows.append({'month':i+1,'cash':q(cash),'orders':q(orders),'inventory':q(inventory),'operating_profit':q(orders*(c.price-cost)-c.fixed_cost-marketing)})
    return {'model_version':'operations-0.1.0','seed':p.seed,'runs':n,'monthly':rows,'summary':{'closing_cash':q(cash),'minimum_cash':q(minimum),'cash_shortfall_frequency':float(np.mean(minimum<0)),'inventory_bottleneck_frequency':float(np.mean(stockout)),'lost_orders':q(lost),'uncollected_revenue':q(receipts[h:].sum(axis=0)),'unpaid_purchases':q(payments[h:].sum(axis=0))},'disclaimer':'Conditional model frequencies, not calibrated predictions. Monthly settlement; COGS uses month-of-sale cost proxy. Separate from original proof model.'}
