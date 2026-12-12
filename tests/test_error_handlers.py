from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend.error_handlers import (
    internal_server_error_handler
)


app = FastAPI(debug=False)

app.add_exception_handler(
    Exception,
    internal_server_error_handler
)


@app.get("/unexpected-error")
def unexpected_error():

    raise RuntimeError("Sensitive internal information")


@app.get("/not-found")
def not_found():

    raise HTTPException(
        status_code=404,
        detail="Movie not found."
    )


def test_secure_internal_error():

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as client:

        response = client.get("/unexpected-error")

        assert response.status_code == 500

        assert response.json() == {
            "detail": (
                "An unexpected server error occurred. "
                "Please try again later."
            )
        }

        assert "Sensitive internal information" not in response.text

        assert "Traceback" not in response.text
        
        assert response.headers["X-Frame-Options"] == "DENY"

        assert (
            response.headers["X-Content-Type-Options"]
            == "nosniff"
        )

        assert response.headers["Cache-Control"] == "no-store"


def test_existing_http_exception():

    with TestClient(app) as client:

        response = client.get("/not-found")

        assert response.status_code == 404

        assert response.json() == {
            "detail": "Movie not found."
        }