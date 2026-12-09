
import requests

from unittest.mock import patch, MagicMock

from src.tmdb_api import request_movie_details


def test_successful_api_response():

    with patch("src.tmdb_api.create_session") as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Test Film",
            "poster_path": "/test.jpg",
            "vote_average": 8.0,
            "genres": [{"name": "Adventure"}]
        }

        session.get.return_value = response

        result = request_movie_details(
            123,
            "fake-token"
        )

        assert result["title"] == "Test Film"

        assert result["poster"].endswith(
            "/test.jpg"
        )


def test_api_timeout():

    with patch("src.tmdb_api.create_session") as mock:

        session = mock.return_value.__enter__.return_value

        session.get.side_effect = (
            requests.exceptions.Timeout
        )

        result = request_movie_details(
            123,
            "fake-token"
        )

        assert result is None


def test_missing_poster():

    with patch("src.tmdb_api.create_session") as mock:

        session = mock.return_value.__enter__.return_value

        response = MagicMock()

        response.json.return_value = {
            "title": "Test Film",
            "poster_path": None,
            "genres": []
        }

        session.get.return_value = response

        result = request_movie_details(
            123,
            "fake-token"
        )

        assert result["poster"] is None
