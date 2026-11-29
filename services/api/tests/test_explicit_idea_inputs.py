"""Idea numbers are explicit founder statements, never fabricated market data."""
from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


def interpret(description):
    r=client.post('/api/v1/ideas/interpret',json={'description':description,'location':'Chennai'})
    assert r.status_code==200,r.text
    return r.json()


def test_explicit_numbers_are_extracted_with_unverified_provenance(monkeypatch):
    monkeypatch.delenv('VENTURETWIN_LLM_API_KEY',raising=False)
    r=interpret('I want to open a bakery. My budget is ₹4 lakh, setup cost ₹250000, price ₹120 per order, variable cost ₹50 per order and 60 orders per day.')
    values=r['extracted_assumptions']
    assert values['capital']==400000
    assert values['setup_cost']==250000
    assert values['price']==120
    assert values['variable_cost']==50
    assert values['daily_orders']==60
    assert r['extraction_note'].lower().find('founder')>=0
    assert r['source_type']=='unverified_hypothesis'


def test_unrelated_numbers_are_not_treated_as_operating_assumptions():
    r=interpret('I want a retail shop near 7 offices with 400 potential students.')
    assert r['extracted_assumptions']=={}


def test_invalid_zero_or_out_of_range_explicit_numbers_are_skipped():
    r=interpret('My price is ₹0 per order, and I expect 200000000 orders per day.')
    assert r['extracted_assumptions']=={}


def test_input_extraction_survives_absence_of_live_provider(monkeypatch):
    monkeypatch.delenv('VENTURETWIN_LLM_API_KEY',raising=False)
    r=interpret('Coffee kiosk with 30 orders per day and budget ₹300000.')
    assert r['ai_provider']=='offline_rules'
    assert r['extracted_assumptions']['daily_orders']==30
    assert r['extracted_assumptions']['capital']==300000
