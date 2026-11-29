"""Explicit PS-financial intelligence modules: scenario narratives, pricing, risk radar, lineage."""
from __future__ import annotations
from .models import BusinessCase, Shock, MODEL_VERSION
from .engine import monthly_forecast
from .decisions import priorities


def scenarios(c:BusinessCase):
    optimistic=c.model_copy(update={'daily_orders':c.daily_orders*1.15,'variable_cost':c.variable_cost*.95,
                                    'customer_segments':[],
                                    'assumption_sources':{k:v for k,v in c.assumption_sources.items()
                                                          if k not in {'daily_orders','variable_cost'}}})
    baseline=monthly_forecast(c)
    favorable=monthly_forecast(optimistic)
    downside_shock=Shock(demand_drop=.25,competitor_pressure=.1,supply_increase=.15)
    downside=monthly_forecast(c,downside_shock)
    return {'model_version':MODEL_VERSION,'scenarios':[
        {'id':'favorable','label':'Favorable','assumption_changes':{'demand_growth':'+15% base daily orders','variable_cost':'-5%'},'case':optimistic.model_dump(),'shock':Shock().model_dump(),'summary':favorable['summary']},
        {'id':'baseline','label':'Baseline','assumption_changes':{'description':'Founder inputs unchanged'},'case':c.model_dump(),'shock':Shock().model_dump(),'summary':baseline['summary']},
        {'id':'downside','label':'Downside','assumption_changes':{'demand_drop':'25%','competitor_pressure':'10%','supply_cost_rise':'15%'},'case':c.model_dump(),'shock':downside_shock.model_dump(),'summary':downside['summary']}
    ],'note':'These are explicit hypothetical scenario narratives, separate from Monte Carlo percentiles. They are not ranked probability forecasts.'}


def pricing(c:BusinessCase):
    ratios=(.80,.90,1.0,1.05,1.10,1.20)
    options=[]
    for r in ratios:
        trial=c.model_copy(update={'price':round(c.reference_price*r,2)})
        f=monthly_forecast(trial)
        options.append({'price':trial.price,'relative_to_reference':round(r,3),'demand_orders_month_1':f['monthly'][0]['demand'],'fulfilled_orders_month_1':f['monthly'][0]['orders'],'revenue_month_1':f['monthly'][0]['revenue'],'operating_profit_month_1':f['monthly'][0]['operating_profit'],'contribution_per_order':round(trial.price-trial.variable_cost,2),'capacity_bottleneck_month_1':f['monthly'][0]['unmet_orders']>0})
    best=max(options,key=lambda x:x['operating_profit_month_1'])
    return {'model_version':MODEL_VERSION,'price_elasticity_assumed':c.price_elasticity,'reference_price':c.reference_price,'options':options,'best_under_assumptions':best,'disclaimer':'Not observed willingness to pay or real optimal price; elasticity is supplied, uncalibrated and may vary by segment.'}


def risks(c:BusinessCase,shock:Shock|None=None):
    shock=shock or Shock();f=monthly_forecast(c,shock);s=f['summary'];rows=f['monthly'];r=[]
    def add(code,label,level,trigger,action):r.append({'id':code,'label':label,'severity':level,'trigger':trigger,'mitigation':action,'basis':'conditional financial model'})
    if s['first_cash_shortfall_month'] is not None:
        add('liquidity','Cash shortfall','critical',f"Cash turns negative in month {s['first_cash_shortfall_month']}; gap {s['capital_gap']:.0f}",'Reduce costs, increase real verified demand or arrange sufficient capital before commitments.')
    elif s['minimum_cash']<c.capital*.1:
        add('liquidity','Thin liquidity buffer','warning',f"Minimum modeled cash {s['minimum_cash']:.0f}",'Verify working capital and maintain contingency funding.')
    if c.price<=c.variable_cost:add('unit_margin','Nonpositive unit contribution','critical',f"Price {c.price:.2f} ≤ variable cost {c.variable_cost:.2f}",'Validate pricing and procurement economics; volume alone cannot fix unit loss.')
    if not s['break_even_feasible']:add('break_even','Break-even infeasible within capacity','critical',f"Required quantity {s['break_even_monthly_orders']} exceeds capacity {s['maximum_monthly_capacity']}",'Redesign pricing, fixed costs, equipment, staffing, or inventory capacity.')
    if any(x['unmet_orders']>0 for x in rows):add('capacity','Orders blocked by operational capacity','warning',f"Modelled unmet orders in at least one period; primary bound is {s['monthly_bottleneck']}",'Inspect equipment, staffing and stock replenishment before scaling demand.')
    if c.source_type!='observed':add('evidence','Customer demand unverified','warning',f"Input source is {c.source_type}; no representative customer validation is on record",'Run targeted customer interviews and paid pilot tests before investing.')
    if not r:add('monitor','No modeled rule breach','info','Current assumptions do not cross the configured deterministic thresholds.','Still stress-test uncertainty; absence of a modeled breach is not proof of viability.')
    return {'model_version':MODEL_VERSION,'risks':r,'risk_count':len(r),'disclaimer':'Rules flag model conditions, not independently calibrated startup-failure probabilities or a legal compliance evaluation.'}


def lineage(c:BusinessCase,metric:str):
    # Reusable DAG skeleton, including source labels, formula, and applied constraints.
    mapping={
     'revenue':(['daily_orders','operating_days','price','reference_price','marketing','reference_marketing','price_elasticity','competitor_multiplier','capacity_per_day','staff_capacity_per_day','stock_limit_per_month'],'fulfilled_orders × selling_price'),
     'operating_profit':(['price','variable_cost','fixed_cost','marketing','daily_orders','capacity_per_day','staff_capacity_per_day','stock_limit_per_month'],'fulfilled_orders×(price−variable_cost)−fixed−marketing'),
     'closing_cash':(['capital','setup_cost','daily_orders','price','variable_cost','fixed_cost','marketing','operating_days','capacity_per_day','staff_capacity_per_day','stock_limit_per_month'],'initial_capital−setup_cost+sum(monthly_operating_cashflow)'),
     'break_even':(['fixed_cost','marketing','price','variable_cost','operating_days','capacity_per_day','staff_capacity_per_day','stock_limit_per_month'],'(fixed+marketing)/(price−variable_cost), subject to capacity'),
    }
    if metric not in mapping:raise ValueError('Supported metrics: '+', '.join(mapping))
    deps,formula=mapping[metric]
    def source_row(key):
        source=c.assumption_sources.get(key)
        return {'field':key,'value':getattr(c,key),
                'source_type':source.basis if source else c.source_type,
                'source_title':source.source_title if source else 'No per-variable source recorded',
                'source_digest_sha256':source.source_digest_sha256 if source else '',
                'method':source.method if source else '',
                'verified_external_source':False}
    return {'model_version':MODEL_VERSION,'metric':metric,'formula':formula,
            'inputs':[source_row(key) for key in deps],
            'note':'Calculated formula dependencies with per-input source labels where recorded. Labels and references are not independent authentication or empirical causality.'}
