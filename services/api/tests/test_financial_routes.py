"""Additive endpoints retain legacy finance and proof contract."""
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase

client=TestClient(app)


def test_integrated_finance_api_and_consistency():
    c=BusinessCase(months=2)
    payload={'plan':{'case':c.model_dump(),'initial_inventory_units':100,
                     'reorder_quantity_units':0},'runs':100,'seed':77}
    r=client.post('/api/v1/finance/integrated',json=payload)
    assert r.status_code==200,r.text
    data=r.json()
    assert data['cost_breakdown']['opening_inventory_spending']==5000
    assert data['deterministic']['monthly'][0]['orders']==100
    assert data['stochastic']['seed']==77
    assert client.post('/api/v1/finance/integrated',json={**payload,'runs':20001}).status_code==422


def test_reverse_financial_constraints_api():
    c=BusinessCase(months=2,daily_orders=0,capital=1000,setup_cost=0,
                   marketing=0,fixed_cost=100)
    r=client.post('/api/v1/reverse/financial-constraints',json={
        'case':c.model_dump(),'target':'maximum_fixed_cost','target_minimum_cash':0})
    assert r.status_code==200,r.text
    assert r.json()['value']==500
    assert client.post('/api/v1/reverse/financial-constraints',json={
        'case':c.model_dump(),'target':'bogus'}).status_code==422


def test_timed_rescue_api_and_legacy_proof_replay():
    c=BusinessCase(months=2)
    plan={'case':c.model_dump(),'runs':100,'seed':12}
    timed=client.post('/api/v1/operations/rescue/timed',json={
        'plan':plan,'activation_month':2,'max_upfront_spend':10000})
    assert timed.status_code==200,timed.text
    assert timed.json()['activation_month']==2
    assert all(x['activation_month']==2 for x in timed.json()['candidates'])
    fixed=next(x for x in timed.json()['candidates'] if x['action']=='reduce_fixed_10pct')
    assert fixed['monthly_cash_delta_p50'][0]==0
    assert len(fixed['monthly_cash_delta_p50'])==c.months
    assert client.post('/api/v1/operations/rescue/timed',json={
        'plan':plan,'activation_month':3}).status_code==422
    receipt=client.post('/api/v1/proofs',json={'case':c.model_dump(),'runs':100})
    assert receipt.status_code==200
    validation=client.post('/api/v1/proofs/verify',json={'certificate':receipt.json()})
    assert validation.status_code==200 and validation.json()['valid']
    baseline=client.post('/api/v1/finance/forecast',json={'case':BusinessCase().model_dump()})
    assert baseline.json()['monthly'][0]['operating_profit']==14200


def test_financial_apis_reject_unmodeled_payload_fields():
    case=BusinessCase(months=2).model_dump()
    assert client.post('/api/v1/finance/integrated',json={
        'plan':{'case':case},'runs':100,'fake_financing':1000000}).status_code==422
    assert client.post('/api/v1/reverse/financial-constraints',json={
        'case':case,'target':'minimum_added_capital','fake_bank_approval':True}).status_code==422
    assert client.post('/api/v1/operations/rescue/timed',json={
        'plan':{'case':case,'runs':100},'fake_supplier_quote':200}).status_code==422
