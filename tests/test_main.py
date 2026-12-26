from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_demo_data():
    response = client.get("/demo/data")
    assert response.status_code == 200
    assert response.text == "First message from AWS Ecs"

def test_health():
    response = client.get("/actuator/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP"}
