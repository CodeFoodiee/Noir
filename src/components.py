
import streamlit as st
import base64
import html

from pathlib import Path
from src.tmdb_api import fetch_movie_details
from src.explainer import explain_recommendation

BASE_DIR = Path(__file__).resolve().parent.parent


# Load fallback poster
@st.cache_data
def load_placeholder():

    path = BASE_DIR / "assets" / "placeholder.svg"

    if path.is_file() and path.stat().st_size > 0:

        svg_data = path.read_bytes()

    else:

        svg_data = """
<svg xmlns="http://www.w3.org/2000/svg"
     width="500" height="750"
     viewBox="0 0 500 750">

    <rect width="500" height="750"
          fill="#141414"/>

    <rect x="20" y="20"
          width="460" height="710"
          rx="10" fill="none"
          stroke="#D4AF37"
          stroke-opacity="0.3"/>

    <text x="250" y="365"
          fill="#D4AF37"
          font-size="58"
          font-family="Arial"
          font-weight="bold"
          letter-spacing="12"
          text-anchor="middle">NOIR.</text>

    <text x="250" y="410"
          fill="#888888"
          font-size="20"
          font-family="Arial"
          text-anchor="middle">
        POSTER UNAVAILABLE
    </text>

</svg>
""".encode("utf-8")

    encoded = base64.b64encode(svg_data).decode("utf-8")

    return f"data:image/svg+xml;base64,{encoded}"


# Render movie card
def render_movie_card(movie, show_scores=False):

    movie_id = int(movie["id"])
    title = str(movie["title"])

    # Fetch movie details
    details = fetch_movie_details(movie_id)

    # Poster handling
    poster = details.get("poster") if details else None

    if not poster:
        poster = load_placeholder()

    # Default metadata
    year = "—"
    rating = "—"
    genres = "Genre unavailable"

    if details:

        year = (
            details.get("release_date") or ""
        )[:4] or "—"

        if details.get("rating") is not None:
            rating = f"{details['rating']:.1f}/10"

        genres = (
            " · ".join(details.get("genres", [])[:2])
            or "Genre unavailable"
        )

    # Escape HTML content
    safe_title = html.escape(title, quote=True)
    safe_poster = html.escape(poster, quote=True)
    safe_genres = html.escape(genres)
    safe_year = html.escape(year)
    safe_rating = html.escape(rating)

    # Render HTML directly
    card_html = f"""
<div class="movie-card">

    <img class="movie-poster"
         src="{safe_poster}"
         alt="{safe_title}"
         loading="lazy">

    <div class="movie-title"
         title="{safe_title}">
        {safe_title}
    </div>

    <div class="movie-meta">
        {safe_year} ·
        <span class="movie-rating">
            ★ {safe_rating}
        </span>
    </div>

    <div class="movie-genres">
        {safe_genres}
    </div>

</div>
"""

    st.html(card_html)

    # Similarity score
    if show_scores:

        score = float(movie["similarity_score"])

        st.caption(
            f"Cosine similarity: {score:.3f}"
        )

    # Movie information
    with st.expander("About this film"):

        if details:

            st.write(
                details.get("overview")
                or "Description unavailable."
            )

            if details.get("runtime"):
                st.caption(
                    f"{details['runtime']} minutes"
                )

        else:

            st.caption(
                "Movie details temporarily unavailable."
            )

        st.markdown(
            "[View on TMDB]"
            f"(https://www.themoviedb.org/movie/{movie_id})"
        )


# Render cinematic hero banner
def render_hero_banner(movie_id, movie_title):

    details = fetch_movie_details(int(movie_id)) or {}

    # Extract movie information
    title = details.get("title") or movie_title
    backdrop = details.get("backdrop")
    overview = (
        details.get("overview")
        or "Movie description currently unavailable."
    )

    year = (
        details.get("release_date") or ""
    )[:4]

    runtime = details.get("runtime")
    rating = details.get("rating")
    genres = details.get("genres") or []

    # Escape HTML content
    safe_title = html.escape(str(title))
    safe_overview = html.escape(overview)
    safe_year = html.escape(year)

    # Backdrop image
    backdrop_html = ""

    if backdrop:
        safe_backdrop = html.escape(backdrop, quote=True)

        backdrop_html = f"""
        <img class="hero-backdrop"
             src="{safe_backdrop}"
             alt="">
        """

    # Rating
    rating_html = ""

    if rating is not None:
        rating_html = f"""
        <span class="hero-rating">
            ★ {rating:.1f}/10
        </span>
        """

    # Release year
    year_html = ""

    if year:
        year_html = f"<span>{safe_year}</span>"

    # Runtime
    runtime_html = ""

    if runtime:
        hours, minutes = divmod(int(runtime), 60)

        runtime_html = (
            f"<span>{hours}h {minutes}m</span>"
        )

    # Genre tags
    genre_html = "".join(
        f'<span class="hero-genre">{html.escape(genre)}</span>'
        for genre in genres[:4]
    )

    # Hero banner HTML
    hero_html = f"""
<section class="noir-hero">

    {backdrop_html}

    <div class="hero-overlay"></div>

    <div class="hero-content">

        <div class="hero-label">
            YOUR SELECTED FILM
        </div>

        <h1 class="hero-title">
            {safe_title}
        </h1>

        <div class="hero-metadata">

            {rating_html}
            {year_html}
            {runtime_html}

        </div>

        <div class="hero-genres">
            {genre_html}
        </div>

        <p class="hero-overview">
            {safe_overview}
        </p>

        <a class="hero-link"
           href="https://www.themoviedb.org/movie/{int(movie_id)}"
           target="_blank"
           rel="noopener noreferrer">
            Explore film ↗
        </a>

    </div>

</section>
"""

    st.html(hero_html)


# Render recommendation explanation
def render_explanation(
    selected_movie_id,
    recommended_movie_id
):

    with st.expander("Why this movie?"):

        explanation = explain_recommendation(
            selected_movie_id,
            recommended_movie_id
        )

        if not explanation:

            st.caption(
                "Explanation unavailable."
            )

            return

        categories = {
            "directors": "Shared directors",
            "cast": "Shared actors",
            "genres": "Shared genres",
            "keywords": "Shared themes"
        }

        explanation_html = ""

        for key, label in categories.items():

            values = explanation.get(key, [])

            if not values:
                continue

            tags = "".join(
                f'<span class="explanation-tag">'
                f'{html.escape(str(value))}'
                f'</span>'
                for value in values[:5]
            )

            explanation_html += f"""
<div class="explanation-group">
    <div class="explanation-label">
        {label}
    </div>

    <div class="explanation-tags">
        {tags}
    </div>
</div>
"""

        if explanation_html:

            st.html(explanation_html)

        else:

            st.caption(
                "No exact metadata matches found. "
                "The recommendation may be based "
                "on similar movie description terms."
            )
