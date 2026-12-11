from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from backend.main import app


def test_concurrent_health_requests():
    client = TestClient(app)

    def request_health(_):
        response = client.get("/api/health")
        return response.status_code

    with ThreadPoolExecutor(max_workers=20) as pool:
        statuses = list(pool.map(request_health, range(100)))

    assert len(statuses) == 100
    assert all(status == 200 for status in statuses)
