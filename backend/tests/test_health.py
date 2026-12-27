from fastapi.testclient import TestClient

from daurcomm_api.main import app


def test_liveness_returns_alive() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive", "service": "daurcomm-api"}
