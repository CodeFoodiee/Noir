
import pytest

from fastapi.testclient import TestClient
from backend.main import app


INTERSTELLAR_ID = 157336
CONTACT_ID = 686


@pytest.fixture(scope="module")
def client():

    with TestClient(app) as test_client:
        yield test_client


# Test API root
def test_root(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["version"] == "2.0.0"


# Test server health
def test_health(client):

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["movies_loaded"] > 0


# Test movie catalogue
def test_movie_catalogue(client):

    response = client.get("/api/movies")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] > 0
    assert len(data["movies"]) == data["total"]


# Test movie search
def test_movie_search(client):

    response = client.get(
        "/api/movies/search",
        params={"q": "Interstellar"}
    )

    assert response.status_code == 200

    movies = response.json()["movies"]

    assert any(
        movie["id"] == INTERSTELLAR_ID
        for movie in movies
    )


# Test case-insensitive search
def test_case_insensitive_search(client):

    response = client.get(
        "/api/movies/search",
        params={"q": "interstellar"}
    )

    assert response.status_code == 200
    assert response.json()["total"] > 0


# Test recommendation counts
@pytest.mark.parametrize("count", [5, 10, 15, 20, 25, 35, 40])
def test_recommendation_count(client, count):

    response = client.get(
        f"/api/recommendations/{INTERSTELLAR_ID}",
        params={"top_n": count}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == count
    assert len(data["recommendations"]) == count


# Ensure selected movie is excluded
def test_no_self_recommendation(client):

    response = client.get(
        f"/api/recommendations/{INTERSTELLAR_ID}"
    )

    assert response.status_code == 200

    recommendations = response.json()["recommendations"]

    assert all(
        movie["id"] != INTERSTELLAR_ID
        for movie in recommendations
    )


# Ensure similarity scores are ranked
def test_similarity_ranking(client):

    response = client.get(
        f"/api/recommendations/{INTERSTELLAR_ID}"
    )

    assert response.status_code == 200

    scores = [
        movie["similarity_score"]
        for movie in response.json()["recommendations"]
    ]

    assert scores == sorted(scores, reverse=True)
    assert all(0 < score <= 1.000001 for score in scores)


# Test explainability
def test_explanation(client):

    response = client.get(
        f"/api/explanations/{INTERSTELLAR_ID}/{CONTACT_ID}"
    )

    assert response.status_code == 200

    explanation = response.json()["explanation"]

    assert "Science Fiction" in explanation["genres"]
    assert "Matthew McConaughey" in explanation["cast"]


# Test combined discovery API without external requests
@pytest.mark.parametrize("include_explanations", [True, False])
def test_discovery(client, monkeypatch, include_explanations):

    monkeypatch.setattr(
        "backend.main.fetch_multiple_movies",
        lambda ids: {mid: None for mid in ids}
    )

    response = client.get(
        f"/api/discover/{INTERSTELLAR_ID}",
        params={
            "top_n": 5,
            "include_explanations": include_explanations
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["selected_movie"]["id"] == INTERSTELLAR_ID
    assert data["total"] == 5

    for movie in data["recommendations"]:

        assert "details" in movie
        assert movie["details"] is None

        assert (
            "explanation" in movie
        ) == include_explanations


# Test invalid movie ID
def test_invalid_movie(client):

    response = client.get("/api/discover/999999999")

    assert response.status_code == 404


# Test invalid recommendation count
@pytest.mark.parametrize("count", [0, 41])
def test_invalid_count(client, count):

    response = client.get(
        f"/api/discover/{INTERSTELLAR_ID}",
        params={"top_n": count}
    )

    assert response.status_code == 422
