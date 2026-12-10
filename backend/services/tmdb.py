
import os
import logging
import requests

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
MAX_CACHE_ENTRIES = 256
MAX_WORKERS = 4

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
def fetch_movie_details(movie_id: int):

    movie_id = int(movie_id)

    with cache_lock:

        cached = movie_cache.get(movie_id)

        if cached is not None:
            return cached

    token = os.getenv("TMDB_ACCESS_TOKEN")

    if not token:
        logger.warning("TMDB access token is missing.")
        return None

    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json"
    }

    try:

        with create_session() as session:

            response = session.get(
                f"{BASE_URL}/movie/{movie_id}",
                headers=headers,
                params={"language": "en-US"},
                timeout=(5, 10)
            )

            response.raise_for_status()

            data = response.json()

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

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        details = list(
            executor.map(
                fetch_movie_details,
                movie_ids
            )
        )

    return dict(zip(movie_ids, details))
