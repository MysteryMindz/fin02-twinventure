"""10k-path reproducible uncertainty simulator; probability conditional on assumptions.
Paired comparisons use identical random streams (common random numbers).
"""
from __future__ import annotations
import numpy as np
from .models import BusinessCase, Shock, MODEL_VERSION
from .engine import demand_factor, month_parameters


def simulate(c: BusinessCase, shock: Shock | None = None, *, seed: int = 42, runs: int = 10000) -> dict:
    shock = shock or Shock()
    rng = np.random.default_rng(seed)
    macro = rng.normal(size=(runs, 1))
    demand_idio = rng.normal(size=(runs, c.months))
    cost_idio = rng.normal(size=(runs, c.months))
    # Shared adverse macro moves demand and cost in opposite directions.
    dm = 0.10 * macro + c.demand_volatility * demand_idio
    cm = 0.055 * macro + c.cost_volatility * cost_idio
    d_mult = np.exp(-dm - (0.10**2 + c.demand_volatility**2)/2)
    c_mult = np.exp(cm - (0.055**2 + c.cost_volatility**2)/2)
    capacity = min(c.capacity_per_day * c.operating_days, c.staff_capacity_per_day * c.operating_days, c.stock_limit_per_month)
    demand = np.empty((runs,c.months)); orders = np.empty_like(demand); profits = np.empty_like(demand)
    for i in range(c.months):
        marketing, demand_shock, variable_cost, _ = month_parameters(c, shock, i + 1)
        mean_orders = max(0.0, c.daily_orders * c.operating_days * demand_factor(c, c.price, marketing) * c.competitor_multiplier * demand_shock * (1+c.monthly_growth)**i)
        demand[:,i] = mean_orders * d_mult[:,i]
        orders[:,i] = np.minimum(demand[:,i], capacity)
        profits[:,i] = orders[:,i] * (c.price - variable_cost*c_mult[:,i]) - c.fixed_cost - marketing
    starting_cash = c.capital - c.setup_cost
    cash = starting_cash + np.cumsum(profits, axis=1)
    cash_trajectory = np.concatenate([np.full((runs,1),starting_cash), cash],axis=1)
    shortage = np.any(cash_trajectory < 0,axis=1)
    failed_at = np.where(cash_trajectory < 0,np.arange(c.months+1)[None,:],np.inf).min(axis=1)
    def q(arr):
        return {"p10":round(float(np.percentile(arr,10)),2),"p50":round(float(np.percentile(arr,50)),2),"p90":round(float(np.percentile(arr,90)),2)}
    series = [{"month":i+1,"cash":q(cash[:,i]),"profit":q(profits[:,i]),"orders":q(orders[:,i])} for i in range(c.months)]
    return {"model_version":MODEL_VERSION,"seed":seed,"runs":runs,"horizon_months":c.months,"summary":{"cash_shortfall_frequency":round(float(shortage.mean()),5),"capacity_bottleneck_frequency":round(float(np.any(demand>capacity,axis=1).mean()),5),"closing_cash":q(cash[:,-1]),"closing_profit":q(profits[:,-1]),"positive_closing_cash_frequency":round(float((cash[:,-1]>=0).mean()),5),"first_failure_histogram":{str(i):int((failed_at==i).sum()) for i in range(c.months+1) if np.any(failed_at==i)}},"monthly":series,"disclaimer":"Model-conditional frequencies, NOT real-world calibrated probability of startup success."}


def paired_cash_delta(base: BusinessCase, changed: BusinessCase, shock: Shock, seed: int, runs: int) -> dict:
    # The same seed produces the same independent standard normals for both cases.
    # For full pathwise differences, use the paired closed-form sampler below.
    rng=np.random.default_rng(seed)
    months=min(base.months,changed.months)
    macro=rng.normal(size=(runs,1)); dz=rng.normal(size=(runs,months)); cz=rng.normal(size=(runs,months))
    def cash(c):
        dm=np.exp(-.10*macro-c.demand_volatility*dz-(.10**2+c.demand_volatility**2)/2)
        cm=np.exp(.055*macro+c.cost_volatility*cz-(.055**2+c.cost_volatility**2)/2)
        cap=min(c.capacity_per_day*c.operating_days,c.staff_capacity_per_day*c.operating_days,c.stock_limit_per_month)
        cash_out=np.full(runs,c.capital-c.setup_cost,dtype=float)
        minimum=np.copy(cash_out)
        for i in range(months):
            marketing,ds,v,_=month_parameters(c,shock,i+1)
            expected=max(0,c.daily_orders*c.operating_days*demand_factor(c,c.price,marketing)*c.competitor_multiplier*ds*(1+c.monthly_growth)**i)
            orders=np.minimum(expected*dm[:,i],cap)
            cash_out += orders*(c.price-v*cm[:,i])-c.fixed_cost-marketing
            minimum=np.minimum(minimum,cash_out)
        return cash_out,minimum
    b, b_min=cash(base); c, c_min=cash(changed)
    delta=c-b
    return {"seed":seed,"runs":runs,"delta_closing_cash":{"p10":round(float(np.percentile(delta,10)),2),"p50":round(float(np.percentile(delta,50)),2),"p90":round(float(np.percentile(delta,90)),2)},"base_cash_shortfall_frequency":round(float(np.mean(b_min<0)),5),"changed_cash_shortfall_frequency":round(float(np.mean(c_min<0)),5),"mean_improvement":round(float(delta.mean()),2),"identical_model_zero_delta":bool(np.array_equal(delta,np.zeros_like(delta)))}
