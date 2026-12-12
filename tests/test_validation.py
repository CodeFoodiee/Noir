import pytest

from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize("movie_id", [
    "-1",
    "0",
    "abc",
    "2147483648",
])
def test_invalid_movie_id(client, movie_id):

    response = client.get(
        f"/api/discover/{movie_id}"
    )

    assert response.status_code == 422


@pytest.mark.parametrize("top_n", [
    0,
    -1,
    41,
    100,
])
def test_invalid_recommendation_count(client, top_n):

    response = client.get(
        "/api/discover/157336",
        params={"top_n": top_n}
    )

    assert response.status_code == 422


@pytest.mark.parametrize("query", [
    "",
    "   ",
    "a" * 201,
])
def test_invalid_search_query(client, query):

    response = client.get(
        "/api/movies/search",
        params={"q": query}
    )

    assert response.status_code == 422