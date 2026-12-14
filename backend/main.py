import logging
import os

from backend.middleware.security_headers import (
    SecurityHeadersMiddleware
)
from backend.services.tmdb import (
    fetch_movie_details,
    fetch_multiple_movies
)
from backend.error_handlers import (
    internal_server_error_handler
)

from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware

from src.recommender import load_models, recommend
from backend.services.explainer import explain_recommendation
from backend.config import CORS_ORIGINS
from backend.middleware.rate_limit import RateLimitMiddleware

logger = logging.getLogger("uvicorn.error")

# Load trained models once when the server starts
@asynccontextmanager
async def lifespan(app: FastAPI):

    movies, vectors = load_models()

    app.state.movies = movies
    app.state.vectors = vectors

    logger.info(
        "NOIR: %s movies loaded successfully.",
        f"{len(movies):,}"
    )

    yield

    get_ranked_recommendations.cache_clear()
    logger.info("NOIR: Application shutdown complete.")

app = FastAPI(
    title="Noir API",
    description="Intelligent Movie Discovery and Recommendation API",
    version="2.0.0",
    lifespan=lifespan,
    debug=False,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Global exception handling
app.add_exception_handler(
    Exception,
    internal_server_error_handler
)

# API Rate Limiting
app.add_middleware(RateLimitMiddleware)

# React frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
    expose_headers=[
        "Retry-After",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
    ]
)

# HTTP security headers
app.add_middleware(SecurityHeadersMiddleware)


# Welcome endpoint
@app.get("/")
def root():

    return {
        "name": "NOIR",
        "version": "2.0.0",
        "message": "Every great film leads to another."
    }


# Health check
@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "service": "Noir API",
        "movies_loaded": len(app.state.movies),
        "commit": os.getenv("RENDER_GIT_COMMIT", "local")
    }


# Return available movies
@app.get("/api/movies")
def get_movies():

    movies = app.state.movies

    return {
        "total": len(movies),
        "movies": (
            movies[["id", "title"]]
            .sort_values("title")
            .to_dict(orient="records")
        )
    }


# Search movies
@app.get("/api/movies/search")
def search_movies(
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(10, ge=1, le=50)
):

    q=q.strip()
    if not q:
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty."
        )
    movies = app.state.movies

    matches = movies[
        movies["title"].str.contains(
            q,
            case=False,
            regex=False,
            na=False
        )
    ].sort_values("title")

    results = matches.head(limit)

    return {
        "query": q,
        "total": len(matches),
        "movies": results[["id", "title"]].to_dict(
            orient="records"
        )
    }


# Cache recommendation rankings
@lru_cache(maxsize=256)
def get_ranked_recommendations(movie_id: int):

    return recommend(
        movie_id,
        app.state.movies,
        app.state.vectors,
        top_n=40
    )


# Generate recommendations
@app.get("/api/recommendations/{movie_id}")
def get_recommendations(
    movie_id: int = Path(..., ge=1, le=2147483647),
    top_n: int = Query(5, ge=1, le=40)
):

    movies = app.state.movies

    selected = movies[movies["id"] == movie_id]

    if selected.empty:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    recommendations = get_ranked_recommendations(
        movie_id
    ).head(top_n)

    return {
        "selected_movie": {
            "id": movie_id,
            "title": str(selected.iloc[0]["title"])
        },
        "total": len(recommendations),
        "recommendations": recommendations.to_dict(
            orient="records"
        )
    }

# Explain movie recommendations
@app.get("/api/explanations/{movie_id}/{recommended_id}")
def get_explanation(
    movie_id: int = Path(..., ge=1, le=2147483647),
    recommended_id: int = Path(..., ge=1, le=2147483647)
):

    explanation = explain_recommendation(
        movie_id,
        recommended_id
    )

    if explanation is None:
        raise HTTPException(
            status_code=404,
            detail="Movie metadata not found."
        )

    return {
        "selected_movie_id": movie_id,
        "recommended_movie_id": recommended_id,
        "explanation": explanation
    }

# Retrieve movie information from TMDB
@app.get("/api/movies/{movie_id}")
def get_movie_details(movie_id: int = Path(..., ge=1, le=2147483647)):

    movies = app.state.movies

    if movies[movies["id"] == movie_id].empty:

        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    details = fetch_movie_details(movie_id)

    if details is None:

        raise HTTPException(
            status_code=503,
            detail="Movie information temporarily unavailable."
        )

    return details

# Combined movie discovery endpoint
@app.get("/api/discover/{movie_id}")
def discover_movie(
    movie_id: int = Path(..., ge=1, le=2147483647),
    top_n: int = Query(5, ge=1, le=40),
    include_explanations: bool = True,
    include_selected_details: bool = True
):

    movies = app.state.movies

    selected = movies[movies["id"] == movie_id]

    if selected.empty:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    # Generate recommendations
    recommendations = get_ranked_recommendations(
        movie_id
    ).head(top_n)

    # Collect recommendation movie ids
    movie_ids = [
        int(mid)
        for mid in recommendations["id"]
    ]

    # Include selected movie metadata when requested
    if include_selected_details:
        movie_ids.insert(0, movie_id)

    # Fetch movie information concurrently
    movie_details = fetch_multiple_movies(movie_ids)

    # Selected movie information
    selected_movie = {
        "id": movie_id,
        "title": str(selected.iloc[0]["title"]),
        "details": movie_details.get(movie_id)
    }

    # Build enriched recommendations
    enriched_recommendations = []

    for _, movie in recommendations.iterrows():

        recommended_id = int(movie["id"])

        result = {
            "id": recommended_id,
            "title": str(movie["title"]),
            "similarity_score": float(
                movie["similarity_score"]
            ),
            "details": movie_details.get(recommended_id)
        }

        if include_explanations:

            result["explanation"] = explain_recommendation(
                movie_id,
                recommended_id
            )

        enriched_recommendations.append(result)

    return {
        "selected_movie": selected_movie,
        "total": len(enriched_recommendations),
        "recommendations": enriched_recommendations
    }
