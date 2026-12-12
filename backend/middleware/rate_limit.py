import math

from collections import deque
from threading import RLock
from time import monotonic

from cachetools import TTLCache
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


WINDOW_SECONDS = 60
MAX_TRACKED_KEYS = 10000


request_history = TTLCache(
    maxsize=MAX_TRACKED_KEYS,
    ttl=WINDOW_SECONDS
)

rate_lock = RLock()


def get_rate_limit(path):

    if path == "/api/health":
        return None

    if path == "/api/movies/search":
        return "search", 120

    if path.startswith("/api/discover/"):
        return "discover", 20

    if path.startswith("/api/movies/"):
        return "details", 60

    if path.startswith("/api/recommendations/"):
        return "recommendations", 60

    if path.startswith("/api/explanations/"):
        return "explanations", 60

    if path == "/api/movies":
        return "catalogue", 10

    if path.startswith("/api/"):
        return "default", 60

    return None


class RateLimitMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):

        if request.method == "OPTIONS":
            return await call_next(request)

        rule = get_rate_limit(request.url.path)

        if rule is None:
            return await call_next(request)

        category, limit = rule

        client_ip = (
            request.client.host
            if request.client else "unknown"
        )

        key = (client_ip, category)

        with rate_lock:

            now = monotonic()

            history = request_history.get(
                key,
                deque()
            )

            while history and (
                now - history[0] >= WINDOW_SECONDS
            ):
                history.popleft()

            if len(history) >= limit:

                retry_after = max(
                    1,
                    math.ceil(
                        WINDOW_SECONDS - (now - history[0])
                    )
                )

                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Too many requests. Please try again later."
                    },
                    headers={
                        "Retry-After": str(retry_after),
                        "X-RateLimit-Limit": str(limit),
                        "X-RateLimit-Remaining": "0",
                    }
                )

            history.append(now)
            request_history[key] = history

            remaining = limit - len(history)

        response = await call_next(request)

        response.headers["X-RateLimit-Limit"] = str(limit)

        response.headers["X-RateLimit-Remaining"] = str(
            remaining
        )

        return response