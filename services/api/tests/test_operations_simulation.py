from app.operations_simulation import OperationsSimulation, simulate_operations
from app.models import BusinessCase
from fastapi.testclient import TestClient
from app.main import app

def test_reproducibility():
    p=OperationsSimulation(runs=100)
    assert simulate_operations(p)==simulate_operations(p)

def test_no_stock():
    p=OperationsSimulation(runs=100,initial_inventory_units=0,reorder_quantity_units=0)
    r=simulate_operations(p)
    assert r['summary']['inventory_bottleneck_frequency']==1
    assert all(x['orders']['p90']==0 for x in r['monthly'])
    assert r['summary']['closing_cash']['p50']==400000-250000-12*95000

def test_delayed_collection():
    p=OperationsSimulation(runs=100)
    a=simulate_operations(p); b=simulate_operations(p.model_copy(update={'customer_collection_delay_months':2}))
    assert b['summary']['closing_cash']['p50']<=a['summary']['closing_cash']['p50']
    assert b['summary']['uncollected_revenue']['p50']>0

def test_api():
    r=TestClient(app).post('/api/v1/simulation/operations',json={'runs':100})
    assert r.status_code==200 and r.json()['runs']==100
