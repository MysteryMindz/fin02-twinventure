from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase


client = TestClient(app)


def test_observation_is_saved_only_for_its_case_and_does_not_change_forecast(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'observations.sqlite3')
    case = BusinessCase(daily_orders=40)
    before = client.post('/api/v1/finance/forecast', json={'case': case.model_dump()}).json()
    observation = {
        'case': case.model_dump(), 'assumption': 'daily_orders',
        'metric': 'Paid orders per open day', 'observed_value': 35,
        'unit': 'orders/day', 'sample_size': 14,
        'method': 'Dated till records across weekdays and weekends',
        'source_type': 'reported_observation',
        'start_date': '2026-11-01', 'end_date': '2026-11-14',
        'source_note': 'Founder-reported till ledger for 1-14 November 2026',
    }
    created = client.post('/api/v1/validation/observations', json=observation)
    assert created.status_code == 200, created.text
    row = created.json()
    assert row['id']
    assert row['verification_status'] == 'unverified_user_report'
    assert row['assumption'] == 'daily_orders'
    listing = client.post('/api/v1/validation/observations/list', json={'case': case.model_dump()})
    assert listing.status_code == 200
    assert [x['id'] for x in listing.json()['observations']] == [row['id']]
    other = client.post('/api/v1/validation/observations/list', json={'case': BusinessCase().model_dump()})
    assert other.json()['observations'] == []
    after = client.post('/api/v1/finance/forecast', json={'case': case.model_dump()}).json()
    assert after == before


def test_observation_requires_provenance_and_valid_metric(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'observations.sqlite3')
    base = {'case': BusinessCase().model_dump(), 'assumption': 'daily_orders',
            'metric': 'Paid orders', 'observed_value': 4, 'unit': 'orders/day',
            'sample_size': 12, 'method': 'Dated open-day records',
            'source_type': 'reported_observation', 'start_date': '2026-11-01',
            'end_date': '2026-11-12', 'source_note': ''}
    assert client.post('/api/v1/validation/observations', json=base).status_code == 422
    assert client.post('/api/v1/validation/observations', json={**base, 'source_note': 'Till ledger reviewed', 'sample_size': -1}).status_code == 422
    assert client.post('/api/v1/validation/observations', json={**base, 'source_note': 'Till ledger reviewed', 'assumption': 'imaginary_score'}).status_code == 422
