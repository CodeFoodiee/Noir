
import json
import streamlit as st

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
METADATA_PATH = BASE_DIR / "data" / "movie_metadata.json"


# Load movie metadata
@st.cache_resource(show_spinner=False)
def load_metadata():

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# Find common movie features
def find_common_features(first, second):

    return sorted(
        set(first).intersection(set(second))
    )


# Generate movie explanation
def explain_recommendation(
    selected_movie_id,
    recommended_movie_id
):

    metadata = load_metadata()

    selected = metadata.get(
        str(selected_movie_id)
    )

    recommended = metadata.get(
        str(recommended_movie_id)
    )

    if not selected or not recommended:
        return None

    shared_genres = find_common_features(
        selected["genres"],
        recommended["genres"]
    )

    shared_cast = find_common_features(
        selected["cast"],
        recommended["cast"]
    )

    shared_directors = find_common_features(
        selected["directors"],
        recommended["directors"]
    )

    shared_keywords = find_common_features(
        selected["keywords"],
        recommended["keywords"]
    )

    return {
        "genres": shared_genres,
        "cast": shared_cast,
        "directors": shared_directors,
        "keywords": shared_keywords
    }
