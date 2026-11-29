import json
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase,Shock
from app.engine import monthly_forecast
from app.simulation import simulate,paired_cash_delta
from app.decisions import attack,reverse,rescue,priorities,autopsy
from app.evidence import preview
from app.proof import create_proof,verify_proof

client=TestClient(app)

def test_health_exposes_only_valid_render_revision(monkeypatch):
    monkeypatch.setenv('RENDER_GIT_COMMIT', 'A' * 40)
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['source_revision'] == 'a' * 40
    monkeypatch.setenv('RENDER_GIT_COMMIT', 'untrusted-revision-value')
    assert client.get('/health').json()['source_revision'] is None

def test_finance_fixture():
    c=BusinessCase()
    f=monthly_forecast(c)
    assert f['monthly'][0]['orders']==1560
    assert f['monthly'][0]['revenue']==187200
    assert f['monthly'][0]['operating_profit']==14200
    assert f['after_setup_cash']==150000
    assert f['summary']['break_even_daily_whole_orders']==53
    assert f['summary']['closing_cash']==320400

def test_shocked_demand_and_cash():
    c=BusinessCase()
    shocked=monthly_forecast(c,Shock(demand_drop=.25))
    assert shocked['monthly'][0]['operating_profit']==-13100
    assert shocked['summary']['first_cash_shortfall_month']==12
    assert shocked['summary']['closing_cash']==-7200

def test_price_baseline_and_marketing_reference():
    c=BusinessCase()
    assert monthly_forecast(c)['monthly'][0]['orders']==c.daily_orders*c.operating_days
    assert monthly_forecast(c.model_copy(update={'price':132}))['monthly'][0]['demand']<1560
    assert monthly_forecast(c.model_copy(update={'marketing':30000}))['monthly'][0]['demand']>1560

def test_capacity_stock_staff_and_no_demand():
    c=BusinessCase(stock_limit_per_month=400,staff_capacity_per_day=30,capacity_per_day=100)
    r=monthly_forecast(c)
    assert r['monthly'][0]['orders']==400
    assert r['monthly'][0]['unmet_orders']>0
    assert not r['summary']['break_even_feasible']
    assert monthly_forecast(c.model_copy(update={'daily_orders':0}))['monthly'][0]['orders']==0
    assert monthly_forecast(c.model_copy(update={'operating_days':0}))['monthly'][0]['orders']==0

def test_invalid_cases():
    import pytest
    with pytest.raises(Exception):BusinessCase(price=0)
    with pytest.raises(Exception):BusinessCase(variable_cost=-1)
    assert monthly_forecast(BusinessCase(variable_cost=150))['summary']['break_even_monthly_orders'] is None

def test_monte_carlo_reproducibility_and_ranges():
    c=BusinessCase()
    a=simulate(c,seed=2026,runs=500);b=simulate(c,seed=2026,runs=500)
    assert a==b
    assert a['summary']['closing_cash']['p10']<=a['summary']['closing_cash']['p50']<=a['summary']['closing_cash']['p90']
    assert 0<=a['summary']['cash_shortfall_frequency']<=1
    assert paired_cash_delta(c,c,Shock(),42,500)['identical_model_zero_delta']

def test_attack_respects_budget_and_monotonicity():
    c=BusinessCase()
    r=attack(c,.4,.3,.3,1,5)
    s=r['worst_feasible_shock']
    assert s['demand_drop']/.4+s['competitor_pressure']/.3+s['supply_increase']/.3<=1.00001
    assert r['lowest_cash']<=monthly_forecast(c)['summary']['minimum_cash']
    assert r['evaluated_candidates']>1

def test_autopsy_and_reverse():
    c=BusinessCase()
    report=autopsy(c,Shock(demand_drop=.25))
    assert len(report['stages'])==4
    r=reverse(c,Shock(),target_cash=0,by_month=12)
    assert r['feasible'] and r['minimum_modeled_daily_demand']>=0
    assert reverse(c.model_copy(update={'capacity_per_day':1,'staff_capacity_per_day':1}),Shock(),target_cash=5e6,by_month=12)['feasible'] is False

def test_rescue_paired_and_budget():
    c=BusinessCase()
    r=rescue(c,Shock(demand_drop=.25),seed=17,runs=500,max_upfront_spend=10000)
    assert r['evaluated']>0
    assert all(x['upfront_cost']<=10000 for x in r['candidates'])
    assert any(x['paired']['mean_improvement']>0 for x in r['candidates'])

def test_evidence_updates_and_bad_csv():
    c=BusinessCase()
    csv_data='date,orders,open_day,source_type\n2026-11-01,30,1,synthetic\n2026-11-02,20,1,synthetic\n'
    p=preview(c,csv_data)
    assert p['suggested_daily_orders']<60
    assert any('Synthetic' in w for w in p['warnings'])
    import pytest
    with pytest.raises(ValueError):preview(c,csv_data+'2026-11-02,20,1,synthetic\n')
    with pytest.raises(ValueError):preview(c,'date,orders,open_day,source_type\n2026-11-01,-1,1,observed\n')
    with pytest.raises(ValueError):preview(c,'date,orders,open_day,source_type\n2026-11-01,20,1,synthetic,unexpected\n')
    with pytest.raises(ValueError):preview(c,'date,orders,open_day,source_type\n2026-11-01,20,1\n')
    with pytest.raises(ValueError):preview(c,'date,orders,open_day,source_type\n2099-01-01,20,1,observed\n')
    with pytest.raises(ValueError):preview(c,'date,date,orders,open_day,source_type\n2026-11-01,2026-11-01,20,1,synthetic\n')

def test_proof_tampering_and_recompute():
    c=BusinessCase()
    proof=create_proof(c,Shock(),42,300)
    assert verify_proof(proof)['valid']
    proof['case']['price']=999
    assert not verify_proof(proof)['valid']

def test_api_end_to_end():
    case=BusinessCase().model_dump()
    r=client.get('/health');assert r.status_code==200
    f=client.post('/api/v1/finance/forecast',json={'case':case});assert f.status_code==200
    s=client.post('/api/v1/simulation/run',json={'case':case,'runs':300});assert s.status_code==200
    saved=client.get('/api/v1/runs/'+s.json()['run_id']);assert saved.status_code==200
    assert saved.json()['result']['summary']==s.json()['summary']
    attacked=client.post('/api/v1/attack/find',json={'case':case});assert attacked.status_code==200
    rescue_response=client.post('/api/v1/rescue/search',json={'case':case,'runs':300});assert rescue_response.status_code==200
    priority=client.post('/api/v1/evidence/priorities',json={'case':case});assert priority.status_code==200
    assert len(priority.json()['priorities'])>=5
    pilot='date,orders,open_day,source_type\n2026-11-01,30,1,synthetic\n2026-11-02,20,1,synthetic\n'
    up=client.post('/api/v1/evidence/apply-update',json={'case':case,'csv_text':pilot,'accept_update':True});assert up.status_code==200
    revision=up.json()
    revised_forecast=monthly_forecast(BusinessCase.model_validate(revision['new_case']))
    assert revision['old_closing_cash']==f.json()['summary']['closing_cash']
    assert revision['new_closing_cash']==revised_forecast['summary']['closing_cash']
    assert revision['closing_cash_change']==round(revision['new_closing_cash']-revision['old_closing_cash'],2)
    assert revision['old_first_cash_shortfall_month']==f.json()['summary']['first_cash_shortfall_month']
    assert revision['new_first_cash_shortfall_month']==revised_forecast['summary']['first_cash_shortfall_month']
    assert revision['old_month_one_operating_profit']==f.json()['monthly'][0]['operating_profit']
    assert revision['new_month_one_operating_profit']==revised_forecast['monthly'][0]['operating_profit']
    proof=client.post('/api/v1/proofs',json={'case':case,'runs':300});assert proof.status_code==200
    ver=client.post('/api/v1/proofs/verify',json={'certificate':proof.json()});assert ver.status_code==200 and ver.json()['valid']
    report=client.post('/api/v1/reports',json={'case':case,'runs':300});assert report.status_code==200 and 'VentureTwin' in report.text
    assert client.post('/api/v1/finance/forecast',json={'case':{**case,'price':-1}}).status_code==422

def test_ps_scenario_narratives_pricing_risk_and_lineage():
    from app.insights import scenarios,pricing,risks,lineage
    c=BusinessCase()
    s=scenarios(c)
    assert [x['id'] for x in s['scenarios']]==['favorable','baseline','downside']
    values=[x['summary']['closing_cash'] for x in s['scenarios']]
    assert values[0]>values[1]>values[2]
    p=pricing(c);assert len(p['options'])>=5
    assert any(x['price']==120 and x['operating_profit_month_1']==14200 for x in p['options'])
    assert any(x['id']=='evidence' for x in risks(c)['risks'])
    assert any(x['id']=='liquidity' for x in risks(c,Shock(demand_drop=.25))['risks'])
    l=lineage(c,'closing_cash');assert 'capital' in [x['field'] for x in l['inputs']]
    for endpoint,body in [('/api/v1/scenarios/compare',{'case':c.model_dump()}),('/api/v1/pricing/options',{'case':c.model_dump()}),('/api/v1/risks',{'case':c.model_dump()}),('/api/v1/lineage',{'case':c.model_dump(),'metric':'revenue'})]:
        assert client.post(endpoint,json=body).status_code==200

def test_request_workload_limits():
    c=BusinessCase(months=60).model_dump()
    assert client.post('/api/v1/simulation/run',json={'case':c,'runs':50000}).status_code==422
    assert client.post('/api/v1/rescue/search',json={'case':c,'runs':20000}).status_code==422
    assert client.post('/api/v1/simulation/run',json={'case':BusinessCase().model_dump(),'runs':1000}).status_code==200


def test_primary_offline_ui_is_served():
    page=client.get('/')
    assert page.status_code==200
    assert 'Startup War Room' in page.text
    assert 'SYNTHETIC DATA' in page.text
    assert 'href="/static/favicon.svg"' in page.text
    assert client.get('/static/style.css').status_code==200
    js=client.get('/static/app.js')
    assert js.status_code==200 and len(js.content)>500
    icon=client.get('/static/favicon.svg')
    assert icon.status_code==200 and 'image/svg+xml' in icon.headers['content-type']
    assert 'href="/static/favicon.svg"' in client.get('/advanced').text

def test_secondary_workload_limits():
    c=BusinessCase(months=60).model_dump()
    assert client.post('/api/v1/strategies/compare',json={'case':c,'changed':c,'runs':20000}).status_code==422
    assert client.post('/api/v1/reports',json={'case':c,'runs':20000}).status_code==422
