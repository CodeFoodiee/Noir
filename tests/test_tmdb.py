
import pytest
import requests

from unittest.mock import patch, MagicMock

from backend.services.tmdb import (
    fetch_movie_details,
    fetch_multiple_movies,
    movie_cache,
    failure_cache,
    cache_lock
)


@pytest.fixture(autouse=True)
def setup_tmdb(monkeypatch):

    monkeypatch.setenv(
        "TMDB_ACCESS_TOKEN",
        "fake-token"
    )

    with cache_lock:
        movie_cache.clear()
        failure_cache.clear()

    yield

    with cache_lock:
        movie_cache.clear()
        failure_cache.clear()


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