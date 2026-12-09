
import time
import logging
import requests
import streamlit as st

from concurrent.futures import ThreadPoolExecutor
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"
BACKDROP_URL = "https://image.tmdb.org/t/p/w1280"

CACHE_TTL = 86400
MAX_CACHE_ENTRIES = 256
MAX_WORKERS = 4

logger = logging.getLogger(__name__)


# Create HTTP session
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


# Get API credentials
def get_access_token():

    try:
        return st.secrets.get("TMDB_ACCESS_TOKEN")

    except FileNotFoundError:
        logger.warning("TMDB secrets file is missing.")
        return None


# Fetch data without using Streamlit inside threads
def request_movie_details(movie_id, token):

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

    except requests.exceptions.HTTPError as error:

        logger.warning(
            "TMDB HTTP %s for movie ID %s",
            error.response.status_code,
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

    return {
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


# Initialize session cache
def get_movie_cache():

    if "tmdb_cache" not in st.session_state:

        st.session_state["tmdb_cache"] = {}

    return st.session_state["tmdb_cache"]


# Retrieve cached movie information
def get_cached_details(movie_id):

    cache = get_movie_cache()

    entry = cache.get(movie_id)

    if entry is None:
        return None

    if time.time() - entry["timestamp"] > CACHE_TTL:

        cache.pop(movie_id, None)

        return None

    return entry["details"]


# Cache successful API responses
def save_cached_details(movie_id, details):

    if details is None:
        return

    cache = get_movie_cache()

    cache[movie_id] = {
        "timestamp": time.time(),
        "details": details
    }

    # Prevent unlimited memory growth
    while len(cache) > MAX_CACHE_ENTRIES:

        oldest_id = min(
            cache,
            key=lambda key: cache[key]["timestamp"]
        )

        cache.pop(oldest_id)


# Fetch individual movie
def fetch_movie_details(movie_id):

    movie_id = int(movie_id)

    # Reuse results from the current render
    batch = st.session_state.get(
        "tmdb_render_batch", {}
    )

    if movie_id in batch:
        return batch[movie_id]

    cached = get_cached_details(movie_id)

    if cached is not None:
        return cached

    token = get_access_token()

    if not token:
        return None

    details = request_movie_details(
        movie_id,
        token
    )

    save_cached_details(movie_id, details)

    return details


# Fetch multiple movies concurrently
def fetch_multiple_movies(movie_ids):

    movie_ids = list(
        dict.fromkeys(int(mid) for mid in movie_ids)
    )

    results = {}
    missing_ids = []

    # Check the cache first
    for movie_id in movie_ids:

        cached = get_cached_details(movie_id)

        if cached is not None:

            results[movie_id] = cached

        else:

            missing_ids.append(movie_id)

    if not missing_ids:
        return results

    token = get_access_token()

    if not token:

        for movie_id in missing_ids:
            results[movie_id] = None

        return results

    # Parallel requests
    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        fetched = executor.map(
            lambda mid: request_movie_details(
                mid, token
            ),
            missing_ids
        )

        for movie_id, details in zip(
            missing_ids,
            fetched
        ):

            results[movie_id] = details

            save_cached_details(
                movie_id,
                details
            )

    return results
