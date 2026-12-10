import sys
import requests

base = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:5000'
health = requests.get(base + '/health', timeout=120)
print('GET /health:', health.status_code, health.json())
assert health.status_code == 200 and health.json()['model_loaded'] is True
valid = dict(age=25, height=178, weight=74, gender='male', activity='moderate')
for payload, expected in [(valid, 200), (dict(valid, age=120), 400), ({'age': 25}, 400)]:
    response = requests.post(base + '/predict', json=payload, timeout=120)
    print('POST /predict:', response.status_code, response.json())
    assert response.status_code == expected
