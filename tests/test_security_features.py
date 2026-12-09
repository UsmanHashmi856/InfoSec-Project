from fastapi.testclient import TestClient
from api import app
from attacks.demo_attacks import run_all
from mpc import PRIME, reconstruct_secret, split_secret

client = TestClient(app)

def test_shamir_round_trip():
    assert reconstruct_secret(split_secret(123456789)) == 123456789

def test_api_health():
    response = client.get('/health')
    assert response.status_code == 200 and response.json()['status'] == 'ok'

def test_api_demo_aggregate():
    response = client.post('/v1/demo/aggregate', json={'participant_salaries': [100, 200, 300]})
    assert response.status_code == 200
    assert response.json()['total'] == 600
    assert response.json()['average'] == '200'

def test_api_rejects_wrong_count():
    assert client.post('/v1/demo/aggregate', json={'participant_salaries': [100, 200]}).status_code == 422

def test_api_rejects_boolean():
    assert client.post('/v1/demo/aggregate', json={'participant_salaries': [100, True, 300]}).status_code == 422

def test_api_rejects_field_overflow():
    assert client.post('/v1/demo/aggregate', json={'participant_salaries': [PRIME, 1, 2]}).status_code == 422

def test_attack_mitigations():
    assert all(item['blocked'] for item in run_all())
