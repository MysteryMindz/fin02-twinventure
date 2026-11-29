from app.operational_decisions import *
from fastapi.testclient import TestClient
from app.main import app

def test_attack_reproducible_and_bounded():
    p=OperationalSearch(plan=OperationsSimulation(runs=100),shock_budget=0)
    r=attack_operations(p)
    assert r['evaluated']==1 and r['worst']['shock']['demand_drop']==0
    assert r==attack_operations(p)

def test_rescue_no_solution():
    p=OperationalSearch(plan=OperationsSimulation(runs=100,initial_inventory_units=0,reorder_quantity_units=0),max_upfront_spend=0,max_shortfall_frequency=0)
    r=rescue_operations(p)
    assert r['recommended'] is None
    assert all(x['assumed_upfront_cost']==0 for x in r['candidates'])

def test_proof_tamper_and_replay():
    cert=operational_proof(OperationsSimulation(runs=100))
    assert verify_operational_proof(cert)['valid']
    cert['result']['summary']['closing_cash']['p50']+=1
    assert not verify_operational_proof(cert)['valid']

def test_api_proof():
    client=TestClient(app)
    r=client.post('/api/v1/operations/proofs',json={'runs':100})
    assert r.status_code==200
    assert client.post('/api/v1/operations/proofs/verify',json={'certificate':r.json()['certificate']}).json()['valid']
