"""Search, explain, compare and prioritize decisions against the financial model."""
from __future__ import annotations
from itertools import product
from math import ceil, floor
from typing import Annotated, Literal
from pydantic import Field

ExperimentCosts = dict[Literal['daily_orders', 'price_elasticity', 'variable_cost', 'fixed_cost',
                               'competitor_multiplier', 'marketing_strength'],
                       Annotated[float, Field(ge=0, le=10_000_000, allow_inf_nan=False)]]
UncertaintyWidths = dict[Literal['daily_orders', 'price_elasticity', 'variable_cost', 'fixed_cost',
                                 'competitor_multiplier', 'marketing_strength'],
                         Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]]
from .models import BusinessCase, Shock, MODEL_VERSION
from .engine import monthly_forecast
from .simulation import simulate, paired_cash_delta


def attack(c: BusinessCase, max_demand_drop=.40, max_competitor_pressure=.30, max_supply_increase=.30, shock_budget=1.5, grid_steps=7):
    # A shared normalized shock budget prevents combining every extreme independently.
    best=None; n=0
    for a,b,d in product(range(grid_steps),repeat=3):
        x=a/(grid_steps-1); y=b/(grid_steps-1); z=d/(grid_steps-1)
        if x+y+z > shock_budget+1e-12: continue
        shock=Shock(demand_drop=x*max_demand_drop,competitor_pressure=y*max_competitor_pressure,supply_increase=z*max_supply_increase)
        result=monthly_forecast(c,shock)
        n+=1
        minimum=result['summary']['minimum_cash']
        closing=result['summary']['closing_cash']
        score=(minimum,closing)
        if best is None or score < best['score']:
            best={'score':score,'shock':shock,'result':result}
    if best is None: raise ValueError('No shock combination is feasible')
    br=best['result']
    return {"model_version":MODEL_VERSION,"status":"failure_found" if br['summary']['first_cash_shortfall_month'] is not None else "no_cash_failure_found_within_bounds", "evaluated_candidates":n,"search_method":"exhaustive normalized grid under sum-of-fractions budget","shock_budget":shock_budget,"objective":"minimize lowest cash balance; tie-breaker closing cash", "worst_feasible_shock":best['shock'].model_dump(),"lowest_cash":br['summary']['minimum_cash'],"first_cash_shortfall_month":br['summary']['first_cash_shortfall_month'],"closing_cash":br['summary']['closing_cash'],"constraints":{"maximum_demand_drop":max_demand_drop,"maximum_competitor_pressure":max_competitor_pressure,"maximum_supply_increase":max_supply_increase},"disclaimer":"Bounded hypothetical stress test, not a market forecast or likelihood."}


def autopsy(c: BusinessCase, shock: Shock):
    base=monthly_forecast(c,Shock()); changed=monthly_forecast(c,shock)
    s=changed['summary']
    if s['first_cash_shortfall_month'] == 0:
        opening=changed['after_setup_cash']
        return {"model_version":MODEL_VERSION,"event":"cash_shortfall","first_cash_shortfall_month":0,
                "analysis_month":0,"analysis_basis":"opening cash after setup, before month one",
                "formula":"starting capital - setup spending = opening cash",
                "stages":[
                    {"variable":"starting_capital","before":c.capital,"after":c.capital,"delta":0,"origin":"founder-entered capital"},
                    {"variable":"setup_cost","before":c.setup_cost,"after":c.setup_cost,"delta":0,"origin":"founder-entered setup spending"},
                    {"variable":"cash_after_setup","before":opening,"after":opening,"delta":0,"origin":"capital - setup; market shock has not begun"}],
                "dependency_graph":_autopsy_dependency_graph(
                    [
                        {"variable":"starting_capital","before":c.capital,"after":c.capital,"delta":0,"origin":"founder-entered capital"},
                        {"variable":"setup_cost","before":c.setup_cost,"after":c.setup_cost,"delta":0,"origin":"founder-entered setup spending"},
                        {"variable":"cash_after_setup","before":opening,"after":opening,"delta":0,"origin":"capital - setup; market shock has not begun"},
                    ], 0, "opening cash after setup, before month one"),
                "unit_contribution_baseline":round(c.price-c.variable_cost,2),
                "assumptions":["Opening cash is already negative before any simulated sales or market shock.",
                               "A later cash recovery does not erase the opening funding gap."]}
    # Explain the actual breach month, not a later recovered month.
    analysis_month=s['first_cash_shortfall_month'] if s['first_cash_shortfall_month'] is not None else c.months
    b=base['monthly'][analysis_month-1]; a=changed['monthly'][analysis_month-1]
    if analysis_month == 1:
        cash_before_base=base['after_setup_cash']; cash_before_changed=changed['after_setup_cash']
        cash_before_origin="cash after setup; no operating month has elapsed"
    else:
        cash_before_base=base['monthly'][analysis_month-2]['closing_cash']
        cash_before_changed=changed['monthly'][analysis_month-2]['closing_cash']
        cash_before_origin="prior month's closing cash carried into this month"
    cash_before={"variable":"cash_before_analysis_month","before":cash_before_base,"after":cash_before_changed,"delta":round(cash_before_changed-cash_before_base,2),"origin":cash_before_origin}
    price_effect= c.price-c.variable_cost
    stages=[{"variable":"modeled_monthly_demand","before":b['demand'],"after":a['demand'],"delta":round(a['demand']-b['demand'],2),"origin":"shock + assumed demand response"},{"variable":"fulfilled_orders","before":b['orders'],"after":a['orders'],"delta":round(a['orders']-b['orders'],2),"origin":"min(demand, staff, equipment, stock)"},{"variable":"operating_profit","before":b['operating_profit'],"after":a['operating_profit'],"delta":round(a['operating_profit']-b['operating_profit'],2),"origin":"revenue - fulfilled*cost - fixed - marketing"},{"variable":"closing_cash","before":b['closing_cash'],"after":a['closing_cash'],"delta":round(a['closing_cash']-b['closing_cash'],2),"origin":"initial capital - setup + cumulative cash operating profit"}]
    return {"model_version":MODEL_VERSION,"event":"cash_shortfall" if s['first_cash_shortfall_month'] is not None else "stress_without_cash_shortfall", "first_cash_shortfall_month":s['first_cash_shortfall_month'],"analysis_month":analysis_month,"analysis_basis":"first modeled cash shortfall, otherwise forecast horizon","formula":"demand -> min(capacity, demand) -> revenue - variable costs - fixed costs - marketing -> cumulative closing cash", "stages":stages,"dependency_graph":_autopsy_dependency_graph(stages,analysis_month,"first modeled shortfall month" if s['first_cash_shortfall_month'] is not None else "forecast horizon",cash_before),"unit_contribution_baseline":round(price_effect,2),"assumptions":["Price elasticity, competitor responses and uncertainty ranges are inputs, not established causal relationships.","Changes after the month shown may be different if shock duration is shorter than the horizon."]}


def _autopsy_dependency_graph(stages: list[dict], analysis_month: int, analysis_basis: str,
                              cash_before: dict | None = None) -> dict:
    """Expose the exact modeled autopsy path and values for its selected month."""
    opening = analysis_month == 0
    units = {
        "modeled_monthly_demand": "orders/month",
        "fulfilled_orders": "orders/month",
        "operating_profit": "INR/month",
        "closing_cash": "INR",
        "cash_before_analysis_month": "INR",
        "starting_capital": "INR",
        "setup_cost": "INR",
        "cash_after_setup": "INR",
    }
    nodes = [
        {
            "id": stage["variable"],
            "label": stage["variable"].replace("_", " ").title(),
            "baseline_value": stage["before"],
            "stressed_value": stage["after"],
            "delta": stage["delta"],
            "unit": units[stage["variable"]],
            "model_origin": stage["origin"],
        }
        for stage in stages
    ]
    if not opening and cash_before:
        nodes.append({
            "id": "cash_before_analysis_month",
            "label": "Cash Before Analysis Month",
            "baseline_value": cash_before["before"],
            "stressed_value": cash_before["after"],
            "delta": cash_before["delta"],
            "unit": units["cash_before_analysis_month"],
            "model_origin": cash_before["origin"],
        })
    edges = (
        [
            {"from": "starting_capital", "to": "cash_after_setup"},
            {"from": "setup_cost", "to": "cash_after_setup"},
        ]
        if opening else
        [
            {"from": "modeled_monthly_demand", "to": "fulfilled_orders"},
            {"from": "fulfilled_orders", "to": "operating_profit"},
            {"from": "cash_before_analysis_month", "to": "closing_cash"},
            {"from": "operating_profit", "to": "closing_cash"},
        ]
    )
    return {
        "graph_version": "failure-autopsy-0.1.0",
        "analysis_month": analysis_month,
        "analysis_basis": analysis_basis,
        "output_node": "cash_after_setup" if opening else "closing_cash",
        "nodes": nodes,
        "edges": edges,
        "limitation": "Computational model dependencies only; not independently established real-world causation.",
    }


def reverse(c: BusinessCase, shock: Shock, target_cash=0, by_month=12):
    if by_month>c.months: raise ValueError('by_month exceeds forecast horizon')
    capacity=min(c.capacity_per_day,c.staff_capacity_per_day,c.stock_limit_per_month/c.operating_days if c.operating_days else 0)
    def evaluate(daily):
        v=monthly_forecast(c.model_copy(update={'daily_orders':daily}),shock)
        return v['monthly'][by_month-1]['closing_cash']
    # Demand is a nonnegative BusinessCase input bounded at 10 million/day.
    # Check zero demand first: additional orders can *lose* money when
    # procurement exceeds sales price, so cash is not always increasing.
    low=0.0
    zero_cash=evaluate(low)
    if zero_cash >= target_cash:
        return {"feasible":True,"minimum_modeled_daily_demand":0.0,"minimum_whole_daily_orders":0,"capacity_per_day":round(capacity,3),"target_cash":target_cash,"by_month":by_month,"cash_at_solution":zero_cash,"residual_cash":round(zero_cash-target_cash,2),"method":"zero-demand boundary verified against finance model","note":"No modeled sales are required to meet this cash target; not a demand forecast."}
    high=min(10_000_000.0,capacity*20+100)
    max_result=evaluate(high)
    if max_result < target_cash:
        return {"feasible":False,"reason":"No feasible nonnegative demand within the tested operational and input bounds reaches the cash target", "capacity_per_day":round(capacity,3),"maximum_achievable_cash":max(zero_cash,max_result),"target_cash":target_cash,"by_month":by_month}
    for _ in range(56):
        mid=(low+high)/2
        if evaluate(mid)>=target_cash: high=mid
        else: low=mid
    required=high
    # Round upward at display precision, then recompute the actual finance
    # kernel: nearest rounding can otherwise turn a feasible answer into one
    # whose cash is just below the promised target.
    display_daily=ceil(required*1000)/1000
    display_cash=evaluate(display_daily)
    if display_cash < target_cash:
        return {"feasible":False,"reason":"Displayed demand precision cannot satisfy the cash target", "capacity_per_day":round(capacity,3),"maximum_achievable_cash":display_cash,"target_cash":target_cash,"by_month":by_month}
    return {"feasible":True,"minimum_modeled_daily_demand":display_daily,"minimum_whole_daily_orders":ceil(required-1e-8),"capacity_per_day":round(capacity,3),"target_cash":target_cash,"by_month":by_month,"cash_at_solution":display_cash,"residual_cash":round(display_cash-target_cash,2),"method":"bounded monotonic bisection with upward rounding and model substitution","note":"This is required assumed demand, not evidence that the customers exist."}


def reverse_financial_target(c: BusinessCase, shock: Shock, target_cash=0, by_month=12, solve_for='daily_orders'):
    """Solve a limited financial control using the *same* forecast as the main UI.

    These are conditional, deterministic month-horizon results. Not evidence
    that suppliers will lower costs, funding is available, or customers exist.
    """
    if solve_for == 'daily_orders':
        return reverse(c, shock, target_cash, by_month)
    if solve_for == 'operating_break_even':
        # This threshold is monthly operating profit, independent of opening
        # capital and setup spend. It answers a different question than runway.
        if by_month < 1 or by_month > c.months:
            raise ValueError('by_month must be within forecast horizon')
        def profit_at(daily: float) -> float:
            trial = c.model_copy(update={'daily_orders': daily})
            return monthly_forecast(trial, shock)['monthly'][by_month - 1]['operating_profit']
        if profit_at(0) >= target_cash:
            solution = 0.0
        else:
            capacity = min(c.capacity_per_day, c.staff_capacity_per_day,
                           c.stock_limit_per_month / c.operating_days if c.operating_days else 0)
            upper = min(10_000_000.0, capacity * 20 + 100)
            if profit_at(upper) < target_cash:
                return {'solve_for':'operating_break_even','feasible':False,
                        'reason':'Target monthly operating profit is unreachable within demand and capacity bounds',
                        'maximum_achievable_operating_profit':round(max(profit_at(0), profit_at(upper)), 2),
                        'target_operating_profit':target_cash,'by_month':by_month}
            lower = 0.0
            for _ in range(56):
                middle = (lower + upper) / 2
                if profit_at(middle) >= target_cash:
                    upper = middle
                else:
                    lower = middle
            solution = ceil(upper * 1000) / 1000
        achieved = profit_at(solution)
        if achieved < target_cash:
            return {'solve_for':'operating_break_even','feasible':False,
                    'reason':'Displayed demand precision cannot meet the monthly operating-profit target',
                    'maximum_achievable_operating_profit':round(achieved, 2),
                    'target_operating_profit':target_cash,'by_month':by_month}
        return {'solve_for':'operating_break_even','feasible':True,
                'minimum_modeled_daily_demand':solution,'minimum_whole_daily_orders':ceil(solution-1e-8),
                'target_operating_profit':target_cash,'by_month':by_month,
                'operating_profit_at_solution':round(achieved, 2),
                'method':'bounded demand bisection with upward rounding and operating-profit substitution',
                'note':'Monthly operating profit excludes starting capital and setup spending; demand remains an assumption.'}
    if by_month < 1 or by_month > c.months:
        raise ValueError('by_month must be within forecast horizon')
    if solve_for not in {'capital', 'fixed_cost', 'price'}:
        raise ValueError('Unsupported reverse solve control')

    def cash_at(field: str, value: float) -> float:
        # An altered modeled input must not retain the old value's provenance.
        sources={key:row for key,row in c.assumption_sources.items() if key != field}
        trial=c.model_copy(update={field:value, 'assumption_sources':sources})
        return monthly_forecast(trial, shock)['monthly'][by_month-1]['closing_cash']

    if solve_for == 'price':
        # Price response can be non-monotonic when elasticity and capacity
        # constraints interact. Search a bounded logarithmic grid, then refine
        # only the first sampled feasible interval. This is an estimate, not a
        # global optimality proof.
        lower, upper, samples = 0.01, 1e8, 1025
        grid=[lower*(upper/lower)**(i/(samples-1)) for i in range(samples)]
        feasible_index=next((i for i,value in enumerate(grid)
                             if cash_at('price',value)>=target_cash),None)
        if feasible_index is None:
            best=max((cash_at('price',value),value) for value in grid)
            return {'solve_for':'price','feasible':False,
                    'reason':'Target not reached at any sampled price within model bounds',
                    'maximum_sampled_cash':round(best[0],2),'best_sampled_price':round(best[1],2),
                    'target_cash':target_cash,'by_month':by_month,
                    'search':'1025-point logarithmic price grid; non-monotonic responses may occur'}
        hi=grid[feasible_index]
        lo=grid[max(0,feasible_index-1)]
        if cash_at('price',lo)>=target_cash:
            price=lo
        else:
            for _ in range(48):
                mid=(lo+hi)/2
                if cash_at('price',mid)>=target_cash: hi=mid
                else: lo=mid
            price=hi
        price=ceil(price*100-1e-9)/100
        achieved=cash_at('price',price)
        if achieved<target_cash:
            price=round(price+0.01,2)
            achieved=cash_at('price',price)
        if price>upper or achieved<target_cash:
            return {'solve_for':'price','feasible':False,
                    'reason':'Price at displayed cent precision does not meet target',
                    'target_cash':target_cash,'by_month':by_month}
        return {'solve_for':'price','feasible':True,'minimum_sampled_price':round(price,2),
                'target_cash':target_cash,'by_month':by_month,'cash_at_solution':round(achieved,2),
                'residual_cash':round(achieved-target_cash,2),
                'method':'1025-point logarithmic price scan with local boundary refinement and forecast substitution',
                'note':'Lowest feasible sampled price estimate, not a global optimum; elasticity, demand and capacity responses remain assumed.'}

    if solve_for == 'capital':
        baseline=cash_at('capital',c.capital)
        increase=max(0.0,target_cash-baseline)
        total=ceil((c.capital+increase)*100-1e-7)/100
        if total > 1e11:
            return {'solve_for':'capital','feasible':False,'reason':'Target requires starting capital beyond the model input limit','target_cash':target_cash,'by_month':by_month}
        achieved=cash_at('capital',total)
        if achieved < target_cash:
            total=round(total+0.01,2)
            if total > 1e11:
                return {'solve_for':'capital','feasible':False,'reason':'Target cannot be reached within allowed starting capital','target_cash':target_cash,'by_month':by_month}
            achieved=cash_at('capital',total)
        return {
            'solve_for':'capital','feasible':achieved>=target_cash,
            'required_total_capital':round(total,2),
            'additional_capital_required':round(max(0,total-c.capital),2),
            'target_cash':target_cash,'by_month':by_month,
            'cash_at_solution':achieved,'residual_cash':round(achieved-target_cash,2),
            'method':'capital adjustment verified against deterministic forecast',
            'note':'Required starting cash for selected month only; not an offer of funding or a guarantee against earlier cash shortfalls.',
        }

    # Fixed operating expenses decrease modeled cash monotonically.
    max_cash=cash_at('fixed_cost',0.0)
    if max_cash < target_cash:
        return {'solve_for':'fixed_cost','feasible':False,'reason':'Even zero fixed monthly expenses cannot meet the cash target','maximum_achievable_cash':max_cash,'target_cash':target_cash,'by_month':by_month}
    limit=1e10
    if cash_at('fixed_cost',limit)>=target_cash:
        value=limit
    else:
        lower,upper=0.0,limit
        for _ in range(64):
            mid=(lower+upper)/2
            if cash_at('fixed_cost',mid)>=target_cash: lower=mid
            else: upper=mid
        value=floor(lower*100+1e-7)/100
    achieved=cash_at('fixed_cost',value)
    if achieved<target_cash:
        value=max(0,round(value-0.01,2))
        achieved=cash_at('fixed_cost',value)
    return {
        'solve_for':'fixed_cost','feasible':achieved>=target_cash,
        'maximum_fixed_cost_per_month':round(value,2),
        'target_cash':target_cash,'by_month':by_month,
        'cash_at_solution':achieved,'residual_cash':round(achieved-target_cash,2),
        'method':'bounded monotonic bisection with cent-level downward rounding and model verification',
        'note':'Upper bound is for total monthly fixed costs, not rent alone; financing, taxes and deferred cash are excluded.',
    }


def rescue(c: BusinessCase, shock: Shock, seed=42, runs=1000,max_upfront_spend=25000,minimum_cash_target=0):
    # Pre-launch interventions; price response uses the same reference price; impacts are not real-world validated.
    options=[
       ('Price +5%',{'price':c.price*1.05},0,'Unverified price-elasticity assumption'),
       ('Price +10%',{'price':c.price*1.10},0,'Unverified price-elasticity assumption'),
       ('Marketing -20%',{'marketing':c.marketing*.8},0,'Could reduce awareness; assumed marketing-response curve'),
       ('Marketing +20%',{'marketing':c.marketing*1.2},0,'Requires incremental ongoing spend'),
       ('Fixed cost -10%',{'fixed_cost':c.fixed_cost*.9},5000,'Requires verified contract/vendor changes'),
       ('Fixed cost -20%',{'fixed_cost':c.fixed_cost*.8},10000,'Requires verified expense reduction'),
       ('Supply cost -10%',{'variable_cost':c.variable_cost*.9},8000,'Requires verified alternative supplier'),
       ('Capacity +25%',{'capacity_per_day':c.capacity_per_day*1.25},18000,'Expansion must be feasible; other bottlenecks may persist'),
       ('Fixed -10% and supply -10%',{'fixed_cost':c.fixed_cost*.9,'variable_cost':c.variable_cost*.9},16000,'Both cost reductions must be independently feasible'),
    ]
    base=monthly_forecast(c,shock)
    reviewed=[]
    for label,changes,cost,warning in options:
        if cost>max_upfront_spend:continue
        altered=c.model_copy(update={**changes,'setup_cost':c.setup_cost+cost})
        f=monthly_forecast(altered,shock)
        paired=paired_cash_delta(c,altered,shock,seed,runs)
        reviewed.append({"name":label,"upfront_cost":cost,"assumptions":warning,"changes":changes,"forecast_closing_cash":f['summary']['closing_cash'],"first_shortfall":f['summary']['first_cash_shortfall_month'],"cash_target_met":f['summary']['minimum_cash']>=minimum_cash_target,"paired":paired})
    reviewed.sort(key=lambda x:(-int(x['cash_target_met']),-x['paired']['mean_improvement']))
    # This is a limited, three-objective non-dominated comparison of the
    # actually evaluated catalog, not a continuously optimized Pareto surface.
    def metrics(item):
        return (item['upfront_cost'], item['paired']['changed_cash_shortfall_frequency'], -item['forecast_closing_cash'])
    frontier=[]
    for candidate in reviewed:
        current=metrics(candidate)
        if not any(all(a<=b for a,b in zip(metrics(other),current)) and metrics(other)!=current for other in reviewed):
            frontier.append(candidate)
    return {"search_scope":"finite_prelaunch_candidate_catalog","pareto_frontier":frontier,"frontier_objectives":["minimize_upfront_cost","minimize_paired_cash_shortfall_frequency","maximize_deterministic_closing_cash"],"model_version":MODEL_VERSION,"baseline":{"closing_cash":base['summary']['closing_cash'],"minimum_cash":base['summary']['minimum_cash'],"first_shortfall":base['summary']['first_cash_shortfall_month']},"seed":seed,"runs":runs,"evaluated":len(reviewed),"status":"feasible_candidate_found" if any(x['cash_target_met'] for x in reviewed) else "no_feasible_rescue_within_actions_and_budget", "candidates":reviewed,"disclaimer":"Pre-launch single/paired action search. Savings, elasticities and supply alternatives must be validated; an apparent model rescue is not proof of feasibility."}


def priorities(c: BusinessCase, experiment_costs: ExperimentCosts | None = None, *,
               uncertainty_widths: UncertaintyWidths | None = None,
               honor_source_records: bool = True):
    baseline=monthly_forecast(c)
    baseline_safe=baseline['summary']['minimum_cash']>=0
    specs=[('daily_orders','Demand',max(1,c.daily_orders*.35),2500,'Pilot daily order test'),('price_elasticity','Price elasticity',max(.05,c.price_elasticity*.5),3000,'Small pricing experiment'),('variable_cost','Unit supply costs',max(1,c.variable_cost*.25),500,'Request multiple supplier quotations'),('fixed_cost','Fixed expenses',max(1,c.fixed_cost*.2),500,'Verify rent and recurring contracts'),('competitor_multiplier','Competitor pressure',max(.05,c.competitor_multiplier*.25),1800,'Local competitor price audit'),('marketing_strength','Marketing response',max(.05,c.marketing_strength*.5),2500,'A/B marketing test')]
    out=[]
    experiment_costs=experiment_costs or {}
    for field,label,width,cost,experiment in specs:
        cost=experiment_costs.get(field,cost)
        value=float(getattr(c,field))
        # model_copy(update=...) does not validate: constrain probes to the typed schema.
        limits=BusinessCase.model_fields[field].metadata
        lower=max(0.0, next((float(m.ge) for m in limits if getattr(m,'ge',None) is not None), 0.0))
        upper=next((float(m.le) for m in limits if getattr(m,'le',None) is not None), float('inf'))
        if uncertainty_widths is not None and field in uncertainty_widths:
            width=value*uncertainty_widths[field]
        lo=max(lower,value-width); hi=min(upper,value+width)
        results=[monthly_forecast(c.model_copy(update={field:v, 'assumption_sources':
                 {k:s for k,s in c.assumption_sources.items() if k != field}}))['summary']['minimum_cash'] for v in (lo,hi)]
        flip_count=sum(int((r>=0)!=baseline_safe) for r in results)
        source=c.assumption_sources.get(field)
        basis=source.basis if source else c.source_type
        # Explicit planning weights reflect whether an input already has a traceable record.
        # They are NOT source verification, empirical reliability, or probability estimates.
        evidence_weight=({'reported_observation':.65,'published_statistic':.8,
                          'observed':.65,'founder_estimate':1.0,'synthetic':1.0}[basis]
                         if honor_source_records else 1.0)
        impact=abs(results[1]-results[0]); priority=round(evidence_weight*(1+2*flip_count)*impact/(1000+cost),3)
        row={"assumption":field,"label":label,"tested_values":[round(lo,4),round(hi,4)],"minimum_cash_range":[round(r,2) for r in results],"decision_flip_samples":flip_count,"priority_heuristic":priority,"source_basis":basis,"externally_verified":False,"evidence_weight":evidence_weight,"experiment":experiment,"estimated_experiment_budget":cost}
        if uncertainty_widths is not None and field in uncertainty_widths:
            row['uncertainty_relative_width']=uncertainty_widths[field]
        out.append(row)
    out.sort(key=lambda x:-x['priority_heuristic'])
    result={"model_version":MODEL_VERSION,"method":"bounded cash sensitivity and classification flips, weighted by recorded source basis and divided by illustrative research cost","priorities":out,"disclaimer":"Heuristic ranking, not causal value-of-information or empirical predictive confidence. Source weights express planning preferences, not verification or measured reliability."}
    if uncertainty_widths:
        result['uncertainty_basis']='Founder-configured relative half-width around each current assumption; probes are clipped to the typed case schema.'
    return result
