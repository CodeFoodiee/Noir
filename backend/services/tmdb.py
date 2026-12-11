
import os
import logging
import requests

from contextlib import nullcontext
from pathlib import Path
from threading import RLock
from concurrent.futures import ThreadPoolExecutor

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

failure_cache = TTLCache(
    maxsize=MAX_CACHE_ENTRIES,
    ttl=FAILURE_CACHE_TTL
)

logger = logging.getLogger(__name__)


# Thread-safe cache
movie_cache = TTLCache(
    maxsize=MAX_CACHE_ENTRIES,
    ttl=CACHE_TTL
)

cache_lock = RLock()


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
def fetch_movie_details(movie_id: int, session=None):

    movie_id = int(movie_id)

    with cache_lock:

        cached = movie_cache.get(movie_id)

        if cached is not None:
            return cached

        if movie_id in failure_cache:
            return None

    token = os.getenv("TMDB_ACCESS_TOKEN")

    if not token:
        logger.warning("TMDB access token is missing.")
        return None

    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json"
    }

    try:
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

            response.raise_for_status()

            data = response.json()

    except (requests.Timeout, requests.ConnectionError):

        with cache_lock:
            failure_cache[movie_id] = True

        logger.warning(
            "Temporary TMDB connection failure for movie ID %s",
            movie_id
        )

        return None

    except (requests.RequestException, ValueError):

        logger.warning(
            "TMDB request failed for movie ID %s",
            movie_id
        )

        return None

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