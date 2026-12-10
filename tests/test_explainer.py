
from backend.services.explainer import (
    find_common_features,
    explain_recommendation
)


def test_common_features():

    first = [
        "Science Fiction",
        "Adventure",
        "Drama"
    ]

    second = [
        "Science Fiction",
        "Action",
        "Adventure"
    ]

    result = find_common_features(
        first,
        second
    )

    assert result == [
        "Adventure",
        "Science Fiction"
    ]


def test_no_common_features():

    result = find_common_features(
        ["Horror"],
        ["Comedy"]
    )

    assert result == []


def test_shared_director():

    result = explain_recommendation(
        157336,  # Interstellar
        27205    # Inception
    )

    assert result is not None

    assert "Christopher Nolan" in result["directors"]


def test_invalid_movie():

    result = explain_recommendation(
        157336,
        -999
    )

    assert result is None
