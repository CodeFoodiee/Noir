import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.middleware.rate_limit import (
    RateLimitMiddleware,
    request_history,
    rate_lock,
)


@pytest.fixture
def client():

    with rate_lock:
        request_history.clear()

    app = FastAPI()

    app.add_middleware(RateLimitMiddleware)

    @app.get("/api/movies")
    def movies():
        return {"status": "ok"}

    @app.get("/api/movies/search")
    def search():
        return {"status": "ok"}

    @app.get("/api/health")
    def health():
        return {"status": "healthy"}

    with TestClient(app) as test_client:
        yield test_client

    with rate_lock:
        request_history.clear()


# Test normal requests
def test_allowed_request(client):

    response = client.get("/api/movies")

    assert response.status_code == 200


# Test rate-limit headers
def test_rate_limit_headers(client):

    response = client.get("/api/movies")

    assert response.headers["X-RateLimit-Limit"] == "10"

    assert response.headers["X-RateLimit-Remaining"] == "9"


# Test excessive requests
def test_rate_limit_exceeded(client):

    for _ in range(10):

        response = client.get("/api/movies")

        assert response.status_code == 200

    response = client.get("/api/movies")

    assert response.status_code == 429

    assert response.headers["X-RateLimit-Remaining"] == "0"

    assert int(response.headers["Retry-After"]) > 0


# Test independent endpoint limits
def test_separate_endpoint_limits(client):

    for _ in range(10):
        client.get("/api/movies")

    assert client.get("/api/movies").status_code == 429

    assert client.get("/api/movies/search").status_code == 200


# Test health endpoint exemption
def test_health_endpoint_exempt(client):

    for _ in range(150):

        response = client.get("/api/health")

        assert response.status_code == 200

    assert "X-RateLimit-Limit" not in response.headers