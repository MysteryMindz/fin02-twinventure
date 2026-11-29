"""User-reported observations must not become independently verified evidence."""
from datetime import date
from fastapi.testclient import TestClient
from app.main import app
from app.models import BusinessCase

client = TestClient(app)


def test_future_reported_customer_observations_are_rejected():
    result = client.post('/api/v1/validation/observations', json={
        'case': BusinessCase().model_dump(),
        'assumption': 'daily_orders', 'metric': 'paid orders',
        'observed_value': 25, 'unit': 'orders/day', 'sample_size': 20,
        'method': 'Recorded daily paid transactions at kiosk',
        'source_type': 'reported_observation', 'source_note': 'Founder-reported pilot',
        'start_date': '2099-01-01', 'end_date': '2099-01-20',
    })
    assert result.status_code == 422


def test_published_source_supplied_by_founder_is_still_not_authenticated():
    payload = {'case': BusinessCase().model_dump(), 'competitors': [],
               'evidence': [{'assumption': 'daily_orders', 'value': 40, 'unit': 'orders/day',
                             'kind': 'published_statistic', 'source_title': 'Unconfirmed founder-submitted publication',
                             'source_url': 'https://example.com/hypothetical-research',
                             'observed_on': '2026-01-01'}]}
    response = client.post('/api/v1/market/evidence-review', json=payload)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result['evidence_authentication_status'] == 'founder_submitted_not_independently_verified'
    assert result['externally_verified_evidence_count'] == 0
    assert result['assumption_coverage']['daily_orders']['has_observed_or_published'] is True
    assert result['assumption_coverage']['daily_orders']['externally_verified'] is False
