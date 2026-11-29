"""Offline idea parsing extracts only explicit founder assumptions, not market facts."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_idea_interpretation_returns_explicit_editable_numeric_suggestions_only():
    response = client.post('/api/v1/ideas/interpret', json={
        'description': 'I will sell 60 coffees per day at a price of Rs 120 per cup. My variable cost is Rs 50 per order. Marketing budget Rs 15000 per month.',
        'location': 'Chennai'})
    assert response.status_code == 200
    body = response.json()
    suggestions = body['editable_assumptions']
    assert suggestions['daily_orders']['value'] == 60
    assert suggestions['price']['value'] == 120
    assert suggestions['variable_cost']['value'] == 50
    assert suggestions['marketing']['value'] == 15000
    assert all(item['source_type'] == 'founder_estimate' for item in suggestions.values())
    assert 'capital' in body['missing_numeric_inputs']
    assert 'fixed_cost' in body['missing_numeric_inputs']
    assert body['numeric_extraction_mode'] == 'offline_explicit_founder_inputs'


def test_ambiguous_and_unlabeled_numbers_are_not_guessed_into_financial_assumptions():
    response = client.post('/api/v1/ideas/interpret', json={
        'description': 'A kiosk with 500 visitors, 20 competitors and 3 staff. Price is Rs 100 or maybe price Rs 150.'})
    assert response.status_code == 200
    body = response.json()
    assert 'daily_orders' not in body['editable_assumptions']
    assert 'price' not in body['editable_assumptions']
    assert 'price' in body['ambiguous_numeric_inputs']


def test_unsupported_archetypes_are_labeled_without_inventing_market_data():
    response = client.post('/api/v1/ideas/interpret', json={
        'description': 'A SaaS subscription app for enterprise CRM with recurring monthly seats.'})
    assert response.status_code == 200
    body = response.json()
    assert body['supported_financial_archetype'] is False
    assert body['editable_assumptions'] == {}
    assert 'market_demand' not in body


def test_idea_interpretation_can_run_when_llm_provider_is_not_configured(monkeypatch):
    monkeypatch.delenv('VENTURETWIN_LLM_API_KEY', raising=False)
    response = client.post('/api/v1/ideas/interpret', json={
        'description': 'A bakery opening in a neighborhood with 40 paid orders daily.'})
    assert response.status_code == 200
    assert response.json()['editable_assumptions']['daily_orders']['value'] == 40
