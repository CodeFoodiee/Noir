
import pytest
import requests

from unittest.mock import patch, MagicMock

from backend.services.tmdb import (
    fetch_movie_details,
    fetch_multiple_movies,
    movie_cache,
    failure_cache,
    cache_lock,
    negative_cache,
    in_flight_requests,
)

from concurrent.futures import ThreadPoolExecutor, Future

from threading import Event


@pytest.fixture(autouse=True)
def setup_tmdb(monkeypatch):

    monkeypatch.setenv(
        "TMDB_ACCESS_TOKEN",
        "fake-token"
    )

    with cache_lock:
        movie_cache.clear()
        failure_cache.clear()
        negative_cache.clear()
        in_flight_requests.clear()
    
    monkeypatch.setattr(
        "backend.services.tmdb.tmdb_retry_until",
        0.0
    )
    
    yield

    with cache_lock:
        movie_cache.clear()
        failure_cache.clear()
        negative_cache.clear()
        in_flight_requests.clear()



def test_successful_api_response():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Test Film",
            "poster_path": "/test.jpg",
            "backdrop_path": "/backdrop.jpg",
            "vote_average": 8.0,
            "release_date": "2026-01-01",
            "runtime": 120,
            "genres": [{"name": "Adventure"}]
        }

        session.get.return_value = response

        result = fetch_movie_details(123)

        assert result["id"] == 123
        assert result["title"] == "Test Film"
        assert result["poster"].endswith("/test.jpg")
        assert result["backdrop"].endswith("/backdrop.jpg")
        assert result["rating"] == 8.0
        assert result["runtime"] == 120
        assert result["genres"] == ["Adventure"]

        response.raise_for_status.assert_called_once()

        assert (
            session.get.call_args.kwargs["headers"]["Authorization"]
            == "Bearer fake-token"
        )


def test_api_timeout():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        session.get.side_effect = requests.exceptions.Timeout

        result = fetch_movie_details(123)

        assert result is None


def test_missing_poster():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Test Film",
            "poster_path": None,
            "backdrop_path": None,
            "genres": []
        }

        session.get.return_value = response

        result = fetch_movie_details(123)

        assert result["poster"] is None
        assert result["backdrop"] is None


def test_missing_access_token(monkeypatch):

    monkeypatch.delenv(
        "TMDB_ACCESS_TOKEN",
        raising=False
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        result = fetch_movie_details(123)

        assert result is None
        mock.assert_not_called()


def test_api_http_error():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError
        )

        session.get.return_value = response

        result = fetch_movie_details(123)

        assert result is None


def test_invalid_json_response():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.side_effect = ValueError(
            "Invalid JSON"
        )

        session.get.return_value = response

        result = fetch_movie_details(123)

        assert result is None


def test_movie_cache():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Cached Film",
            "genres": []
        }

        session.get.return_value = response

        first = fetch_movie_details(123)
        second = fetch_movie_details(123)

        assert first == second
        assert first["title"] == "Cached Film"

        session.get.assert_called_once()


def test_fetch_multiple_movies():

    with patch(
        "backend.services.tmdb.fetch_movie_details"
    ) as mock:

        mock.side_effect = lambda movie_id, session=None: {
            "id": movie_id,
            "title": f"Movie {movie_id}"
        }

        result = fetch_multiple_movies(
            [123, 456, 123]
        )

        assert len(result) == 2
        assert result[123]["title"] == "Movie 123"
        assert result[456]["title"] == "Movie 456"

        assert mock.call_count == 2

def test_connection_reuse(monkeypatch):

    monkeypatch.setattr(
        "backend.services.tmdb.MAX_WORKERS",
        1
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Test Movie",
            "genres": []
        }

        session.get.return_value = response

        result = fetch_multiple_movies(
            [101, 102, 103]
        )

        assert len(result) == 3
        assert all(
            details is not None
            for details in result.values()
        )

        mock.assert_called_once()

        assert session.get.call_count == 3

        mock.return_value.__exit__.assert_called_once()

def test_failure_cache():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        session.get.side_effect = requests.exceptions.Timeout

        assert fetch_movie_details(123) is None
        assert fetch_movie_details(123) is None

        session.get.assert_called_once()

def test_concurrency_slot_unavailable(monkeypatch):

    semaphore = MagicMock()
    semaphore.acquire.return_value = False

    monkeypatch.setattr(
        "backend.services.tmdb.request_semaphore",
        semaphore
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        assert fetch_movie_details(123) is None

        mock.assert_not_called()

        semaphore.release.assert_not_called()

    with cache_lock:
        assert 123 not in failure_cache


def test_concurrency_slot_released_on_failure(monkeypatch):

    semaphore = MagicMock()
    semaphore.acquire.return_value = True

    monkeypatch.setattr(
        "backend.services.tmdb.request_semaphore",
        semaphore
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        session.get.side_effect = requests.exceptions.Timeout

        assert fetch_movie_details(123) is None

        semaphore.acquire.assert_called_once()

        semaphore.release.assert_called_once()

def test_tmdb_rate_limit():

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.status_code = 429
        response.headers = {
            "Retry-After": "60"
        }

        session.get.return_value = response

        assert fetch_movie_details(123) is None

        assert fetch_movie_details(456) is None

        session.get.assert_called_once()


def test_cached_movie_during_tmdb_cooldown(monkeypatch):

    with cache_lock:

        movie_cache[123] = {
            "id": 123,
            "title": "Cached Movie"
        }

    monkeypatch.setattr(
        "backend.services.tmdb.tmdb_retry_until",
        float("inf")
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        result = fetch_movie_details(123)

        assert result["title"] == "Cached Movie"

        mock.assert_not_called()

@pytest.mark.parametrize("status_code", [404, 410])
def test_negative_metadata_cache(status_code):

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()
        response.status_code = status_code

        session.get.return_value = response

        assert fetch_movie_details(123) is None
        assert fetch_movie_details(123) is None

        session.get.assert_called_once()

        with cache_lock:
            assert 123 in negative_cache

def test_batch_negative_cache():

    with cache_lock:
        negative_cache[123] = True

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        result = fetch_multiple_movies([123])

        assert result == {123: None}

        mock.assert_not_called()

def test_concurrent_request_deduplication():

    started = Event()
    release = Event()
    waiting = Event()

    from backend.services import tmdb

    original_result = Future.result

    def observe_wait(future, *args, **kwargs):

        waiting.set()

        return original_result(
            future, *args, **kwargs
        )

    def mock_fetch(movie_id, session=None):

        started.set()

        assert release.wait(timeout=5)

        return {
            "id": movie_id,
            "title": "Shared Movie"
        }

    with patch.object(
        tmdb,
        "_fetch_movie_details",
        side_effect=mock_fetch
    ) as mock:

        with patch.object(
            Future,
            "result",
            observe_wait
        ):

            with ThreadPoolExecutor(max_workers=2) as executor:

                first = executor.submit(
                    fetch_movie_details, 123
                )

                try:

                    assert started.wait(timeout=5)

                    second = executor.submit(
                        fetch_movie_details, 123
                    )

                    assert waiting.wait(timeout=5)

                finally:

                    release.set()

                assert first.result(timeout=5) == (
                    second.result(timeout=5)
                )

        mock.assert_called_once()

    assert not in_flight_requests

def test_concurrency_slot_released_on_success(monkeypatch):

    semaphore = MagicMock()
    semaphore.acquire.return_value = True

    monkeypatch.setattr(
        "backend.services.tmdb.request_semaphore",
        semaphore
    )

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()
        response.status_code = 200

        response.json.return_value = {
            "title": "Test Movie",
            "genres": []
        }

        session.get.return_value = response

        result = fetch_movie_details(123)

        assert result["title"] == "Test Movie"

        semaphore.acquire.assert_called_once()
        semaphore.release.assert_called_once()

def test_tmdb_cooldown_expiration(monkeypatch):

    from backend.services import tmdb

    monkeypatch.setattr(
        tmdb,
        "monotonic",
        lambda: 100.0
    )

    monkeypatch.setattr(
        tmdb,
        "tmdb_retry_until",
        160.0
    )

    assert tmdb.is_tmdb_rate_limited() is True

    monkeypatch.setattr(
        tmdb,
        "monotonic",
        lambda: 161.0
    )

    assert tmdb.is_tmdb_rate_limited() is False

@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_error_not_cached(status_code):

    with patch(
        "backend.services.tmdb.create_session"
    ) as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()
        response.status_code = status_code

        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError
        )

        session.get.return_value = response

        assert fetch_movie_details(123) is None

        with cache_lock:

            assert 123 not in movie_cache
            assert 123 not in negative_cache
            assert 123 not in failure_cache

def test_cached_movie_bypasses_semaphore(monkeypatch):

    semaphore = MagicMock()
    semaphore.acquire.return_value = False

    monkeypatch.setattr(
        "backend.services.tmdb.request_semaphore",
        semaphore
    )

    with cache_lock:

        movie_cache[123] = {
            "id": 123,
            "title": "Cached Movie"
        }

    result = fetch_movie_details(123)

    assert result["title"] == "Cached Movie"

    semaphore.acquire.assert_not_called()
    semaphore.release.assert_not_called()

def test_in_flight_cleanup_after_failure():

    with patch(
        "backend.services.tmdb._fetch_movie_details",
        return_value=None
    ):

        assert fetch_movie_details(123) is None

    with cache_lock:

        assert 123 not in in_flight_requests

def test_in_flight_cleanup_after_exception():

    with patch(
        "backend.services.tmdb._fetch_movie_details",
        side_effect=RuntimeError("Unexpected error")
    ):

        with pytest.raises(RuntimeError):

            fetch_movie_details(123)

    with cache_lock:

        assert 123 not in in_flight_requests