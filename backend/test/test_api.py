from fastapi.testclient import TestClient

from backend.main import _targets, app

client = TestClient(app)


def setup_function():
    _targets.clear()


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_system_metrics():
    response = client.get("/api/system")
    assert response.status_code == 200
    data = response.json()
    assert 0 <= data["cpu_percent"] <= 100
    assert 0 <= data["memory_percent"] <= 100


def test_rejects_private_url():
    response = client.post("/api/targets", json={"name": "Local", "url": "http://127.0.0.1"})
    assert response.status_code == 400


def test_rejects_unsupported_scheme():
    response = client.post("/api/targets", json={"name": "FTP", "url": "ftp://example.com"})
    assert response.status_code == 400


def test_security_headers_and_not_found():
    response = client.get("/missing-page")
    assert response.status_code == 404
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
