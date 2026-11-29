"""Independent synthetic arithmetic fixtures and runtime measurement.

No claims of real-world predictive validity. Run from services/api with:
  python ../../scripts/benchmark_core.py
"""
from __future__ import annotations
import sys,time,json,platform,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services'/'api'))
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast
from app.simulation import simulate, paired_cash_delta
from app.decisions import attack


def reference_month(daily=60, days=26, price=120, variable=50, fixed=80000,
                    marketing=15000, capacity=100, staff=100, stock=100000):
    # Independent simple spreadsheet-style reference, avoiding the app's finance functions.
    fulfilled=min(daily*days,capacity*days,staff*days,stock)
    return {'orders':fulfilled,'revenue':price*fulfilled,'profit':fulfilled*(price-variable)-fixed-marketing}


def reference_case_matches(case):
    expected=reference_month(case.daily_orders,case.operating_days,case.price,
                             case.variable_cost,case.fixed_cost,case.marketing,
                             case.capacity_per_day,case.staff_capacity_per_day,
                             case.stock_limit_per_month)
    observed=monthly_forecast(case)
    first=observed['monthly'][0]
    return (all(abs(first[k if k!='profit' else 'operating_profit']-v)<.001
                for k,v in expected.items())
            and abs(first['closing_cash']-(case.capital-case.setup_cost+expected['profit']))<.001)

def benchmark():
    c=BusinessCase()
    start=time.perf_counter()
    actual=monthly_forecast(c)['monthly'][0]
    ref=reference_month()
    baseline_ok=all(abs(actual[k if k!='profit' else 'operating_profit']-v)<.001 for k,v in ref.items())
    changed=monthly_forecast(c,Shock(demand_drop=.25))['monthly'][0]
    shock_ref=reference_month(daily=45)
    shock_ok=abs(changed['operating_profit']-shock_ref['profit'])<.001
    finance_ms=(time.perf_counter()-start)*1000
    t=time.perf_counter();s=simulate(c,seed=42,runs=10000);simulate_ms=(time.perf_counter()-t)*1000
    t=time.perf_counter();a=attack(c,grid_steps=9);attack_ms=(time.perf_counter()-t)*1000
    t=time.perf_counter();pair=paired_cash_delta(c,c,Shock(),42,1000);paired_ms=(time.perf_counter()-t)*1000
    staff_case=BusinessCase(staff_capacity_per_day=20,months=1)
    stock_case=BusinessCase(stock_limit_per_month=300,months=1)
    zero_days_case=BusinessCase(operating_days=0,months=1)
    slider_cash=monthly_forecast(c,Shock(demand_drop=.25))['summary']['closing_cash']
    assertions={'independent_baseline_arithmetic':baseline_ok,'independent_shock_arithmetic':shock_ok,
                'independent_staff_bottleneck':reference_case_matches(staff_case),
                'independent_stock_bottleneck':reference_case_matches(stock_case),
                'independent_zero_days':reference_case_matches(zero_days_case),
                'seeded_replay_identity':s==simulate(c,seed=42,runs=10000),
                'identical_paired_delta_zero':pair['identical_model_zero_delta'],
                'attack_respects_bounds':a['worst_feasible_shock']['demand_drop']<=.4 and a['worst_feasible_shock']['competitor_pressure']<=.3,
                'bounded_attack_no_better_than_slider':a['lowest_cash']<=slider_cash,
                'quantile_order':s['summary']['closing_cash']['p10']<=s['summary']['closing_cash']['p50']<=s['summary']['closing_cash']['p90']}
    result={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'system':{'python':platform.python_version(),'platform':platform.platform(),'processor':platform.processor()},'model_version':s['model_version'],'cases':'4 pinned synthetic illustrative cases plus baseline shock; spreadsheet-like arithmetic only','runs':10000,'assertions':assertions,'passed':sum(assertions.values()),'total':len(assertions),'time_ms':{'baseline_plus_shock_forecasts':round(finance_ms,2),'monte_carlo_10000_x_12':round(simulate_ms,2),'bounded_attack_grid':round(attack_ms,2),'paired_1000':round(paired_ms,2)},'limitations':['Not a randomized user study','No calibration against observed startup outcomes','Runtimes depend on local CPU and software versions','No commercial vendor comparison has been performed']}
    return result

if __name__=='__main__':
    result=benchmark()
    p=ROOT/'docs'/'benchmark_results.json';p.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    if not all(result['assertions'].values()):raise SystemExit(1)
