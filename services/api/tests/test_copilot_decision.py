"""Offline copilot uses actual Python tools and labels proposed validation work."""
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase, Shock
from app.engine import monthly_forecast

client = TestClient(app)


def test_copilot_shock_explanation_is_calculated_against_baseline():
    case = BusinessCase(months=6)
    shock = Shock(demand_drop=.25, supply_increase=.2)
    response = client.post('/api/v1/copilot/ask', json={
        'case': case.model_dump(), 'shock': shock.model_dump(),
        'question': 'Why did profit change after this demand and supplier shock?'})
    assert response.status_code == 200, response.text
    output = response.json()
    before = monthly_forecast(case)['monthly'][0]['operating_profit']
    after = monthly_forecast(case, shock)['monthly'][0]['operating_profit']
    assert 'baseline_vs_shock' in output['tools_called']
    assert 'model_forecast' in output['evidence_basis']
    assert f'INR {before:,.0f}' in output['answer']
    assert f'INR {after:,.0f}' in output['answer']
    assert output['mode'] == 'offline_restricted_tool_router'


def test_copilot_validation_question_returns_proposed_not_executed_mission():
    response = client.post('/api/v1/copilot/ask', json={
        'case': BusinessCase().model_dump(),
        'question': 'Which validation mission should I run next to test the highest risk assumptions?'})
    assert response.status_code == 200, response.text
    body = response.json()
    assert 'validation_missions' in body['tools_called']
    assert 'proposed' in body['answer'].lower()
    assert 'not executed' in body['answer'].lower()
    assert 'INR' in body['answer']


def test_copilot_responds_offline_without_fake_market_lookup(monkeypatch):
    monkeypatch.delenv('VENTURETWIN_LLM_API_KEY', raising=False)
    response = client.post('/api/v1/copilot/ask', json={
        'question': 'Find verified competitors and their revenue in my area',
        'case': BusinessCase().model_dump()})
    assert response.status_code == 200
    body = response.json()
    assert not any('market_lookup' in item for item in body['tools_called'])
    assert 'not' in body['limitations'].lower()
