import pickle
import numpy as np

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


def load_models():

    with open(MODEL_DIR / "movies.pkl", "rb") as file:
        movies = pickle.load(file)

    with open(MODEL_DIR / "vectors.pkl", "rb") as file:
        vectors = pickle.load(file)

    movies = movies.reset_index(drop=True)

    if len(movies) != vectors.shape[0]:
        raise ValueError("Movie and vector counts do not match.")

    return movies, vectors


def recommend(movie_id, movies, vectors, top_n=5):

    matches = movies.index[
        movies["id"] == movie_id
    ]

    if len(matches) == 0:
        raise ValueError("Movie not found.")

    movie_index = matches[0]

    scores = cosine_similarity(
        vectors[movie_index],
        vectors
    ).flatten()

    ranked_indices = np.argsort(-scores)

    ranked_indices = [
        i for i in ranked_indices
        if i != movie_index and scores[i] > 0
    ][:top_n]

    recommendations = movies.iloc[
        ranked_indices
    ][["id", "title"]].copy()

    recommendations["similarity_score"] = (
        scores[ranked_indices]
    )

    return recommendations.reset_index(drop=True)