
import os
import logging
import requests
from time import monotonic

from contextlib import nullcontext
from pathlib import Path
from threading import RLock, BoundedSemaphore
from concurrent.futures import (ThreadPoolExecutor, Future, TimeoutError as FutureTimeoutError,)

from cachetools import TTLCache
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry



BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"
BACKDROP_URL = "https://image.tmdb.org/t/p/w1280"

CACHE_TTL = 86400
MAX_CACHE_ENTRIES = 1024
MAX_WORKERS = 8
FAILURE_CACHE_TTL = 30
NEGATIVE_CACHE_TTL = 3600

MAX_CONCURRENT_REQUESTS = 8
REQUEST_SLOT_TIMEOUT = 5
IN_FLIGHT_WAIT_TIMEOUT = 15

TMDB_DEFAULT_COOLDOWN = 60

failure_cache = TTLCache(
    maxsize=MAX_CACHE_ENTRIES,
    ttl=FAILURE_CACHE_TTL
)

negative_cache = TTLCache(
    maxsize=MAX_CACHE_ENTRIES,
    ttl=NEGATIVE_CACHE_TTL
)

logger = logging.getLogger(__name__)


# Thread-safe cache
movie_cache = TTLCache(
    maxsize=MAX_CACHE_ENTRIES,
    ttl=CACHE_TTL
)

cache_lock = RLock()
request_semaphore = BoundedSemaphore(MAX_CONCURRENT_REQUESTS)
tmdb_retry_until = 0.0
in_flight_requests = {}

def is_tmdb_rate_limited():

    with cache_lock:
        return monotonic() < tmdb_retry_until


def activate_tmdb_cooldown(response):

    global tmdb_retry_until

    try:

        retry_after = max(
            1,
            int(response.headers.get(
                "Retry-After",
                TMDB_DEFAULT_COOLDOWN
            ))
        )

    except (ValueError, TypeError):

        retry_after = TMDB_DEFAULT_COOLDOWN

    with cache_lock:

        tmdb_retry_until = max(
            tmdb_retry_until,
            monotonic() + retry_after
        )

    logger.warning(
        "TMDB rate limit reached. Cooldown: %s seconds.",
        retry_after
    )

# Create HTTP session with retry support
def create_session():

    retry_strategy = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=False
    )

    session = requests.Session()

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry_strategy)
    )

    return session


# Fetch individual movie details
def _fetch_movie_details(movie_id: int, session=None):

    movie_id = int(movie_id)

    with cache_lock:

        cached = movie_cache.get(movie_id)

        if cached is not None:
            return cached

        if movie_id in failure_cache:
            return None

        if movie_id in negative_cache:
            return None

    token = os.getenv("TMDB_ACCESS_TOKEN")

    if not token:
        logger.warning("TMDB access token is missing.")
        return None

    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json"
    }

    if not request_semaphore.acquire(
        timeout=REQUEST_SLOT_TIMEOUT
    ):

        logger.warning(
            "TMDB concurrency limit reached for movie ID %s",
            movie_id
        )

        return None

    try:

        if is_tmdb_rate_limited():
            return None

        with (
            create_session()
            if session is None
            else nullcontext(session)
        ) as active_session:

            response = active_session.get(
                f"{BASE_URL}/movie/{movie_id}",
                headers=headers,
                params={"language": "en-US"},
                timeout=(5, 10)
            )

            if response.status_code == 429:

                activate_tmdb_cooldown(response)

                return None

            if response.status_code in (404, 410):

                with cache_lock:
                    negative_cache[movie_id] = True

                logger.warning(
                    "TMDB movie record unavailable for ID %s",
                    movie_id
                )

                return None

            response.raise_for_status()

            data = response.json()

    except (requests.exceptions.Timeout,
            requests.exceptions.ConnectionError) as exc:

             with cache_lock:
                failure_cache[movie_id] = True

                logger.warning(
                "TMDB connection failure | movie_id=%s | error=%s",
                movie_id,
                type(exc).__name__
            )

                return None

    except requests.exceptions.HTTPError as exc:

        status_code = (
            exc.response.status_code
            if exc.response is not None
            else "unknown"
        )

        logger.warning(
            "TMDB HTTP failure | movie_id=%s | status=%s",
            movie_id,
            status_code
        )

        return None

    except (requests.exceptions.RequestException, ValueError) as exc:

        logger.warning(
            "TMDB request failure | movie_id=%s | error=%s",
            movie_id,
            type(exc).__name__
        )

        return None

    finally:
        request_semaphore.release()

    poster_path = data.get("poster_path")
    backdrop_path = data.get("backdrop_path")

    details = {
        "id": movie_id,
        "title": data.get("title"),
        "poster": (
            IMAGE_URL + poster_path
            if poster_path else None
        ),
        "backdrop": (
            BACKDROP_URL + backdrop_path
            if backdrop_path else None
        ),
        "overview": data.get("overview", ""),
        "rating": data.get("vote_average"),
        "release_date": data.get("release_date", ""),
        "runtime": data.get("runtime"),
        "genres": [
            genre["name"]
            for genre in data.get("genres", [])
        ]
    }

    with cache_lock:
        movie_cache[movie_id] = details

    return details

# Deduplicate concurrent metadata requests
def fetch_movie_details(movie_id: int, session=None):

    movie_id = int(movie_id)

    with cache_lock:

        cached = movie_cache.get(movie_id)

        if cached is not None:
            return cached

        if movie_id in failure_cache:
            return None

        if movie_id in negative_cache:
            return None

        future = in_flight_requests.get(movie_id)

        is_owner = future is None

        if is_owner:

            future = Future()

            in_flight_requests[movie_id] = future

    # Another caller is already retrieving this movie
    if not is_owner:

        try:

            return future.result(
                timeout=IN_FLIGHT_WAIT_TIMEOUT
            )

        except FutureTimeoutError:

            logger.warning(
                "Timed out waiting for shared TMDB request for movie ID %s",
                movie_id
            )

            return None

    # This caller owns the metadata request
    try:

        result = _fetch_movie_details(
            movie_id,
            session=session
        )

        future.set_result(result)

        return result

    except BaseException as exc:

        future.set_exception(exc)

        raise

    finally:

        with cache_lock:

            in_flight_requests.pop(movie_id, None)

# Fetch multiple movies concurrently
def fetch_multiple_movies(movie_ids):

    movie_ids = list(
        dict.fromkeys(int(mid) for mid in movie_ids)
    )

    results = {}
    missing_ids = []

    with cache_lock:
        for movie_id in movie_ids:

            cached = movie_cache.get(movie_id)

            if cached is not None:
                results[movie_id] = cached

            elif movie_id in failure_cache:
                results[movie_id] = None

            elif movie_id in negative_cache:
                results[movie_id] = None

            else:
                missing_ids.append(movie_id)

    if not missing_ids:
        return results

    worker_count = min(MAX_WORKERS, len(missing_ids))

    batches = [
        missing_ids[i::worker_count]
        for i in range(worker_count)
    ]

    def fetch_batch(batch):
        with create_session() as session:
            return {
                movie_id: fetch_movie_details(
                    movie_id,
                    session=session
                )
                for movie_id in batch
            }

    with ThreadPoolExecutor(
        max_workers=worker_count
    ) as executor:

        for batch_result in executor.map(
            fetch_batch,
            batches
        ):
            results.update(batch_result)

    return {
        movie_id: results.get(movie_id)
        for movie_id in movie_ids
    }