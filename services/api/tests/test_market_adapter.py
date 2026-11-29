import io
import json
from urllib.parse import parse_qs

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def test_market_lookup_uses_category_and_way_center(monkeypatch):
    monkeypatch.setenv('VENTURETWIN_ENABLE_OVERPASS', '1')
    payload = {'elements': [{'type': 'way', 'id': 42, 'tags': {'name': 'Example Cafe', 'amenity': 'cafe'},
                            'center': {'lat': 12.9, 'lon': 80.1}}]}
    seen = {}

    def fake_urlopen(request, timeout):
        seen['query'] = parse_qs(request.data.decode())['data'][0]
        return FakeResponse(json.dumps(payload).encode())

    monkeypatch.setattr('app.main.urllib.request.urlopen', fake_urlopen)
    result = client.post('/api/v1/market/context', json={'category': 'cafe', 'latitude': 12.9,
                  'longitude': 80.1}).json()
    assert result['status'] == 'ok'
    assert 'nwr(' in seen['query'] and 'amenity~' in seen['query']
    assert 'shop' not in seen['query']
    assert result['records'][0]['latitude'] == 12.9
    assert result['records'][0]['url'] == 'https://www.openstreetmap.org/way/42'
    assert result['coverage_warning'] and result['attribution']


def test_unsupported_category_and_disabled_lookup_never_fabricate(monkeypatch):
    monkeypatch.setenv('VENTURETWIN_ENABLE_OVERPASS', '1')
    result = client.post('/api/v1/market/context', json={'category': 'insurance', 'latitude': 12.9,
                  'longitude': 80.1}).json()
    assert result['status'] == 'unsupported_category' and result['records'] == []
    monkeypatch.delenv('VENTURETWIN_ENABLE_OVERPASS')
    result = client.post('/api/v1/market/context', json={'category': 'cafe', 'latitude': 12.9,
                  'longitude': 80.1}).json()
    assert result['status'] == 'unavailable' and result['records'] == []
