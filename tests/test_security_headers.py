from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.middleware.security_headers import (
    SecurityHeadersMiddleware
)


def test_security_headers():

    app = FastAPI()

    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/")
    def root():
        return {"status": "ok"}

    with TestClient(app) as client:

        response = client.get("/")

        assert response.status_code == 200

        assert (
            response.headers["X-Content-Type-Options"]
            == "nosniff"
        )

        assert (
            response.headers["X-Frame-Options"]
            == "DENY"
        )

        assert (
            response.headers["Referrer-Policy"]
            == "strict-origin-when-cross-origin"
        )

        assert (
            response.headers["Permissions-Policy"]
            == "camera=(), microphone=(), geolocation=()"
        )