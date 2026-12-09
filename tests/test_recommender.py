
import pytest

from src.recommender import load_models, recommend


@pytest.fixture(scope="module")
def model_resources():

    return load_models()


def test_model_loading(model_resources):

    movies, vectors = model_resources

    assert len(movies) > 0
    assert len(movies) == vectors.shape[0]


def test_recommendation_count(model_resources):

    movies, vectors = model_resources

    movie_id = 157336  # Interstellar

    results = recommend(
        movie_id,
        movies,
        vectors,
        top_n=5
    )

    assert len(results) == 5


def test_selected_movie_excluded(model_resources):

    movies, vectors = model_resources

    movie_id = 157336

    results = recommend(
        movie_id,
        movies,
        vectors
    )

    assert movie_id not in results["id"].tolist()


def test_similarity_range(model_resources):

    movies, vectors = model_resources

    results = recommend(
        157336,
        movies,
        vectors
    )

    scores = results["similarity_score"]

    assert ((scores >= 0) & (scores <= 1.000001)).all()


def test_similarity_ranking(model_resources):

    movies, vectors = model_resources

    results = recommend(
        157336,
        movies,
        vectors
    )

    assert results[
        "similarity_score"
    ].is_monotonic_decreasing


def test_no_duplicate_recommendations(model_resources):

    movies, vectors = model_resources

    results = recommend(
        157336,
        movies,
        vectors
    )

    assert results["id"].is_unique


def test_invalid_movie_id(model_resources):

    movies, vectors = model_resources

    with pytest.raises(ValueError):

        recommend(
            -999,
            movies,
            vectors
        )
