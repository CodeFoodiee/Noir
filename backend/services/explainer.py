
import json

from pathlib import Path
from functools import lru_cache


BASE_DIR = Path(__file__).resolve().parents[2]

METADATA_PATH = BASE_DIR / "data" / "movie_metadata.json"


# Load metadata once
@lru_cache(maxsize=1)
def load_metadata():

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# Find shared movie attributes
def find_common_features(first, second):

    return sorted(
        set(first).intersection(set(second))
    )


# Generate movie explanation
@lru_cache(maxsize=1024)
def explain_recommendation(
    selected_movie_id: int,
    recommended_movie_id: int
):

    metadata = load_metadata()

    selected = metadata.get(str(selected_movie_id))

    recommended = metadata.get(str(recommended_movie_id))

    if not selected or not recommended:
        return None

    return {
        feature: find_common_features(
            selected.get(feature, []),
            recommended.get(feature, [])
        )
        for feature in [
            "genres",
            "cast",
            "directors",
            "keywords"
        ]
    }
