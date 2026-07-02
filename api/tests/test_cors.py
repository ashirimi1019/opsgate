from __future__ import annotations

from fastapi.testclient import TestClient

from api.app.main import create_app


def test_public_ui_origin_can_call_api() -> None:
    client = TestClient(create_app())

    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
