from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint_status():
    response = client.get("/api/v1/health")

    assert response.status_code == 200


def test_health_endpoint_content():
    response = client.get("/api/v1/health")

    assert response.status_code == 200

def test_health_endpoint_content():
    response = client.get("/api/v1/health")


    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "CyberShield Business Management System"
    assert data["version"] == "1.0.0"
