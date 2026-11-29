import hashlib
from datetime import date

from fastapi.testclient import TestClient

from app.main import app
from app.models import BusinessCase
from app.proof import digest


client = TestClient(app)
PILOT = 'date,orders,open_day,source_type\n2026-11-01,42,1,observed\n2026-11-02,39,1,observed\n'


def test_pilot_updates_only_demand_source_and_lineage(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'provenance.sqlite3')
    case = BusinessCase(source_type='synthetic')
    response = client.post('/api/v1/evidence/apply-update', json={
        'case': case.model_dump(), 'csv_text': PILOT, 'accept_update': True})
    assert response.status_code == 200, response.text
    updated = response.json()['new_case']
    source = updated['assumption_sources']['daily_orders']
    assert source['basis'] == 'reported_observation'
    assert source['value'] == updated['daily_orders']
    assert source['source_digest_sha256'] == hashlib.sha256(PILOT.encode()).hexdigest()
    assert 'price' not in updated['assumption_sources']
    lineage = client.post('/api/v1/lineage', json={'case': updated, 'metric': 'closing_cash'})
    assert lineage.status_code == 200
    inputs = {row['field']: row for row in lineage.json()['inputs']}
    assert inputs['daily_orders']['source_type'] == 'reported_observation'
    assert inputs['price']['source_type'] == 'synthetic'
    assert inputs['daily_orders']['verified_external_source'] is False
    report = client.post('/api/v1/reports', json={'case': updated, 'runs': 100})
    assert report.status_code == 200
    assert 'daily_orders' in report.text and 'reported_observation' in report.text
    assert report.text.index('| 1 |') < report.text.index('### Sources for current model inputs')


def test_provenance_value_must_match_case_and_old_proof_replays():
    case = BusinessCase(assumption_sources={'daily_orders': {
        'basis': 'founder_estimate', 'value': 60, 'source_title': 'Founder input'}})
    assert case.assumption_sources['daily_orders'].value == 60
    invalid = client.post('/api/v1/finance/forecast', json={'case': {
        **case.model_dump(), 'daily_orders': 70}})
    assert invalid.status_code == 422
    proof = client.post('/api/v1/proofs', json={'case': BusinessCase().model_dump(), 'runs': 100}).json()
    proof['case'].pop('assumption_sources')
    proof['digest_sha256'] = digest({k: v for k, v in proof.items() if k != 'digest_sha256'})
    verify = client.post('/api/v1/proofs/verify', json={'certificate': proof})
    assert verify.status_code == 200
    assert verify.json()['valid'] is True


def test_selected_source_updates_one_input_and_proof_replays(tmp_path, monkeypatch):
    from app import storage
    monkeypatch.setattr(storage, 'DB_PATH', tmp_path / 'source.sqlite3')
    case = BusinessCase()
    item = {'assumption': 'price', 'value': 135, 'unit': 'INR/order',
            'kind': 'published_statistic', 'source_title': 'Synthetic test record',
            'source_url': 'https://example.com/test', 'observed_on': date.today().isoformat()}
    changed = client.post('/api/v1/evidence/apply-record', json={
        'case': case.model_dump(), 'item': item, 'confirm_update': True})
    assert changed.status_code == 200, changed.text
    updated = changed.json()['new_case']
    assert updated['assumption_sources']['price']['basis'] == 'published_statistic'
    assert updated['assumption_sources']['price']['source_digest_sha256'] == changed.json()['source_digest_sha256']
    assert 'daily_orders' not in updated['assumption_sources']
    cert = client.post('/api/v1/proofs', json={'case': updated, 'runs': 100}).json()
    verified = client.post('/api/v1/proofs/verify', json={'certificate': cert}).json()
    assert verified['valid'] is True
    favorable = client.post('/api/v1/scenarios/compare', json={'case': updated}).json()
    for scenario in favorable['scenarios']:
        if scenario['id'] == 'favorable':
            assert scenario['case']['assumption_sources']['price']['value'] == 135
            assert 'daily_orders' not in scenario['case']['assumption_sources']
