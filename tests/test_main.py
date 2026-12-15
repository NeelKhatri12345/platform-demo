import os

from fastapi.testclient import TestClient

from app.main import APP_NAME, app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == APP_NAME
    assert "message" in data
    assert data["message"]


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version_default():
    response = client.get("/version")
    assert response.status_code == 200
    # Default when APP_VERSION is unset in test process
    expected = os.environ.get("APP_VERSION", "dev")
    assert response.json() == {"version": expected}