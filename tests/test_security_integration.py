import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.middleware.rate_limit import (
    request_history,
    rate_lock,
)


@pytest.fixture
def client():

    with rate_lock:
        request_history.clear()

    with TestClient(app) as test_client:
        yield test_client

    with rate_lock:
        request_history.clear()


def test_allowed_cors_origin(client):

    origin = "http://localhost:5173"

    response = client.get(
        "/api/health",
        headers={"Origin": origin}
    )

    assert response.status_code == 200

    assert (
        response.headers["Access-Control-Allow-Origin"]
        == origin
    )


def test_disallowed_cors_origin(client):

    response = client.get(
        "/api/health",
        headers={
            "Origin": "https://unauthorized.example"
        }
    )

    assert "Access-Control-Allow-Origin" not in response.headers


def test_security_headers_on_validation_error(client):

    response = client.get("/api/discover/0")

    assert response.status_code == 422

    assert response.headers["X-Frame-Options"] == "DENY"

    assert (
        response.headers["X-Content-Type-Options"]
        == "nosniff"
    )


def test_security_headers_on_rate_limit(client):

    for _ in range(10):
        client.get("/api/movies")

    response = client.get(
        "/api/movies",
        headers={
            "Origin": "http://localhost:5173"
        }
    )

    assert response.status_code == 429

    assert response.headers["X-Frame-Options"] == "DENY"

    assert int(response.headers["Retry-After"]) > 0

    assert (
        response.headers["Access-Control-Allow-Origin"]
        == "http://localhost:5173"
    )

    assert "Retry-After" in response.headers[
        "Access-Control-Expose-Headers"
    ]


def test_security_headers_on_not_found(client):

    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404

    assert response.headers["X-Frame-Options"] == "DENY"