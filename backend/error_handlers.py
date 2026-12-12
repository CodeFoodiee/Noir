from fastapi import Request
from fastapi.responses import JSONResponse

from backend.config import CORS_ORIGINS


async def internal_server_error_handler(
    request: Request,
    exc: Exception
):

    headers = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Permissions-Policy": (
            "camera=(), microphone=(), geolocation=()"
        ),
        "Cache-Control": "no-store",
        "Vary": "Origin",
    }

    origin = request.headers.get("origin")

    if origin in CORS_ORIGINS:
        headers["Access-Control-Allow-Origin"] = origin

    return JSONResponse(
        status_code=500,
        content={
            "detail": (
                "An unexpected server error occurred. "
                "Please try again later."
            )
        },
        headers=headers
    )