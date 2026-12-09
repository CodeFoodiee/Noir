
import time
import streamlit as st

from src.tmdb_api import fetch_multiple_movies
from src.recommender import load_models, recommend
from src.components import (
    render_movie_card,
    render_hero_banner,
    render_explanation
)


# Page configuration
st.set_page_config(
    page_title="Noir | Discover Cinema",
    page_icon="🎬",
    layout="wide"
)


# Custom styling
st.markdown("""
<style>

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
}

.noir-logo {
    font-size: 52px;
    font-weight: 800;
    letter-spacing: 12px;
    color: #D4AF37;
    text-align: center;
}

.noir-heading {
    font-size: 36px;
    font-weight: 600;
    text-align: center;
    color: #F5F5F5;
}

.noir-subtitle {
    color: #999999;
    text-align: center;
    letter-spacing: 2px;
    margin-bottom: 40px;
}

.stButton > button {
    background-color: #D4AF37;
    color: #0A0A0A;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    width: 100%;
}

.stButton > button:hover {
    background-color: #E5C365;
    color: #0A0A0A;
}

[data-testid="stImage"] img {
    border-radius: 8px;
}


.movie-card {
    width: 100%;
    margin-bottom: 10px;
}

.movie-poster {
    display: block;
    width: 100%;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    border-radius: 8px;
    background-color: #141414;
    border: 1px solid #252525;
    transition: transform 0.25s ease,
                border-color 0.25s ease;
}

.movie-poster:hover {
    transform: translateY(-4px);
    border-color: #D4AF37;
}

.movie-title {
    color: #F5F5F5;
    font-size: 15px;
    font-weight: 600;
    line-height: 1.4;
    margin-top: 12px;
    height: 42px;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
}

.movie-meta {
    color: #A0A0A0;
    font-size: 13px;
    margin-top: 4px;
    white-space: nowrap;
}

.movie-rating {
    color: #D4AF37;
    font-weight: 500;
}

.movie-genres {
    color: #808080;
    font-size: 12px;
    margin-top: 6px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}


/* ==================================
   NOIR CINEMATIC HERO BANNER
   ================================== */

.noir-hero {
    position: relative;
    isolation: isolate;
    width: 100%;
    min-height: 450px;
    display: flex;
    align-items: flex-end;
    overflow: hidden;
    border-radius: 30px;
    background-color: #141414;
    border: 1px solid #252525;
    margin-top: 20px;
    margin-bottom: 30px;
}

/* Cinematic backdrop */

.hero-backdrop {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    z-index: -2;
}

/* Gradient overlay */

.hero-overlay {
    position: absolute;
    inset: 0;
    background:
        linear-gradient(
            90deg,
            rgba(0, 0, 0, 0.98) 0%,
            rgba(0, 0, 0, 0.80) 30%,
            rgba(0, 0, 0, 0.30) 70%,
            rgba(0, 0, 0, 0.10) 100%
        ),
        linear-gradient(
            0deg,
            rgba(0, 0, 0, 0.90) 0%,
            transparent 70%
        );
    z-index: -1;
}

/* Movie information */

.hero-content {
    position: relative;
    width: 100%;
    max-width: 700px;
    padding: 40px;
    box-sizing: border-box;
}

.hero-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 4px;
    color: #D4AF37;
    margin-bottom: 12px;
}

.hero-title {
    font-size: clamp(30px, 4vw, 52px) !important;
    font-weight: 800 !important;
    line-height: 1.1 !important;
    letter-spacing: -1.5px;
    color: #F5F5F5 !important;
    margin: 0 0 15px 0 !important;
    padding: 0 !important;
}

.hero-metadata {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 20px;
    color: #CCCCCC;
    font-size: 14px;
    margin-bottom: 18px;
}

.hero-rating {
    color: #D4AF37;
    font-weight: 600;
}

/* Genre badges */

.hero-genres {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
}

.hero-genre {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.20);
    color: #EEEEEE;
    font-size: 11px;
    padding: 5px 12px;
    border-radius: 20px;
}

/* Movie description */

.hero-overview {
    font-size: 14px;
    line-height: 1.8;
    color: #CCCCCC;
    max-width: 550px;
    margin-bottom: 24px;
}

/* Explore button */

.hero-link {
    display: inline-block;
    padding: 10px 24px;
    background: #D4AF37;
    color: #000000 !important;
    border-radius: 5px;
    font-size: 13px;
    font-weight: 600;
    text-decoration: none !important;
    transition: background 0.2s ease;
}

.hero-link:hover {
    background: #E5C365;
    color: #000000 !important;
}

/* Responsive layout */

@media (max-width: 768px) {

    .noir-hero {
        min-height: 380px;
    }

    .hero-content {
        padding: 24px;
        max-width: 100%;
    }

    .hero-title {
        font-size: 32px !important;
    }

    .hero-overview {
        font-size: 13px;
    }

    .hero-overlay {
        background: linear-gradient(
            0deg,
            rgba(0, 0, 0, 0.98),
            rgba(0, 0, 0, 0.35)
        );
    }

}


/* ==================================
   NOIR NAVIGATION BAR
   ================================== */

.navbar-logo {
    color: #D4AF37;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: 8px;
    line-height: 1.4;
    margin: 0;
}

/* Navigation controls */

[data-testid="stRadio"] label {
    font-size: 14px;
    font-weight: 500;
}

/* ==================================
   SEARCH SECTION
   ================================== */

.search-heading {
    text-align: center;
    padding-top: 35px;
    padding-bottom: 25px;
}

.search-eyebrow {
    color: #D4AF37;
    font-size: 11px;
    letter-spacing: 4px;
    font-weight: 500;
    margin-bottom: 16px;
}

.search-title {
    font-size: clamp(30px, 4vw, 48px) !important;
    font-weight: 700 !important;
    letter-spacing: -1.5px;
    color: #F5F5F5 !important;
    margin-bottom: 12px;
}

.search-description {
    color: #999999;
    font-size: 15px;
    line-height: 1.7;
}

/* Search form */

[data-testid="stForm"] {
    border: none;
    padding: 0;
    background: transparent;
}


/* ==================================
   MOVIE SEARCH BAR
   ================================== */

[data-testid="stSelectbox"] .react-aria-ComboBox {
    width: 100%;
}

[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"] {
    height: 52px !important;
    min-height: 52px !important;
    max-height: 52px !important;
    border-radius: 26px !important;
    box-sizing: border-box !important;
    display: flex !important;
    align-items: center !important;
    padding: 0 10px !important;
    border: 1px solid #333333 !important;
    background-color: #141414;
    transition: all 0.3s ease;
}

/* Search input */

[data-testid="stSelectbox"] input[role="combobox"] {
    height: 100% !important;
    padding: 0 10px !important;
    font-size: 16px !important;
    background: transparent !important;
    outline: none !important;
}

/* Search bar hover and focus */

[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:hover,
[data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:focus-within {
    border-color: #D4AF37 !important;
}


/* ==================================
   DISCOVER BUTTON
   ================================== */

[data-testid="stFormSubmitButton"] button {
    height: 52px !important;
    min-height: 52px !important;
    max-height: 52px !important;
    border-radius: 26px !important;
    box-sizing: border-box !important;
    background-color: #D4AF37;
    color: #000000;
    font-size: 16px;
    font-weight: 600;
    border: none;
    padding: 0 24px;
    transition: all 0.3s ease;
}

/* Golden hover glow */

[data-testid="stFormSubmitButton"] button:hover {
    background-color: #E5C365;
    color: #000000;
    box-shadow:
        0 0 10px rgba(212, 175, 55, 0.6),
        0 0 25px rgba(212, 175, 55, 0.4),
        0 0 40px rgba(212, 175, 55, 0.2);
}

/* About page */

.about-title {
    color: #D4AF37;
    font-size: 42px;
    font-weight: 700;
    letter-spacing: 6px;
}

.about-description {
    color: #AAAAAA;
    font-size: 16px;
    line-height: 1.8;
    max-width: 800px;
}

/* Responsive styling */

@media (max-width: 768px) {

    .search-heading {
        padding-top: 20px;
        padding-bottom: 20px;
    }

    .navbar-logo {
        font-size: 26px;
    }

    .search-description {
        font-size: 13px;
    }
}


/* ==================================
   EXPLAINABLE RECOMMENDATIONS
   ================================== */

.explanation-group {
    margin-bottom: 16px;
}

.explanation-label {
    color: #AAAAAA;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.explanation-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}

.explanation-tag {
    display: inline-block;
    background: rgba(212, 175, 55, 0.08);
    border: 1px solid rgba(212, 175, 55, 0.25);
    color: #D4AF37;
    font-size: 11px;
    font-weight: 500;
    padding: 5px 10px;
    border-radius: 20px;
    transition: all 0.25s ease;
}

.explanation-tag:hover {
    background: rgba(212, 175, 55, 0.16);
    border-color: #D4AF37;
    box-shadow: 0 0 10px rgba(212, 175, 55, 0.15);
}

</style>
""", unsafe_allow_html=True)


# Load model resources
@st.cache_resource
def initialize_models():
    return load_models()


movies, vectors = initialize_models()

# Sidebar preferences
with st.sidebar:

    st.header("Preferences")

    st.caption(
        "Personalise your discovery experience."
    )

    st.divider()

    top_n = st.slider(
        "Number of recommendations",
        min_value=5,
        max_value=20,
        value=5,
        step=5,
        key="recommendation_count"
    )

    show_scores = st.toggle(
        "Show similarity scores",
        value=False,
        key="similarity_toggle"
    )
    
    show_explanations = st.toggle(
        "Explain recommendations",
        value=True,
        key="explanation_toggle"
    )

    st.divider()

    st.caption("Recommendation method")
    st.write("Content-Based Filtering")

    st.caption("Similarity algorithm")
    st.write("Cosine Similarity")

    st.divider()

    st.caption("NOIR. | Version 1.0")

# Navigation bar
nav_logo, nav_links = st.columns([5, 2])

with nav_logo:

    st.html(
        '<div class="navbar-logo">NOIR.</div>'
    )

with nav_links:

    page = st.radio(
        "Navigation",
        options=["Discover", "About"],
        horizontal=True,
        label_visibility="collapsed",
        key="navigation"
    )

st.divider()

# About page
if page == "About":

    st.html("""
<div class="about-title">NOIR.</div>

<p class="about-description">
    Noir is an intelligent movie discovery platform
    designed to help you explore cinema through the
    films you already love.
</p>

<p class="about-description">
    Powered by machine learning, Noir analyses movie
    descriptions, genres, keywords, actors and directors
    to recommend films with similar characteristics.
</p>
""")

    st.subheader("The technology behind Noir")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Movies", f"{len(movies):,}")

    with col2:
        st.metric("Algorithm", "TF-IDF")

    with col3:
        st.metric("Version", "1.0")

    st.divider()

    st.subheader("Technology Stack")

    st.write("Python · Pandas · NumPy")
    st.write("Scikit-learn · Streamlit · TMDB API")

    st.divider()

    st.subheader("Data and API Attribution")

    st.image(
        "assets/tmdb-logo.svg",
        width=120
    )

    st.caption(
        "This product uses the TMDB API but "
        "is not endorsed or certified by TMDB."
    )

    st.markdown(
        "[The Movie Database](https://www.themoviedb.org)"
    )
    st.stop()


# Discover page heading
st.html("""
<div class="search-heading">

    <div class="search-eyebrow">
        A NEW WAY TO EXPERIENCE CINEMA
    </div>

    <h1 class="search-title">
        Find your next favourite.
    </h1>

    <p class="search-description">
        Discover extraordinary films inspired
        by the ones you love.
    </p>

</div>
""")

# Movie selection
movie_options = movies.sort_values("title").copy()

movie_options["label"] = movie_options["title"]

duplicate_titles = movie_options["title"].duplicated(
    keep=False
)

movie_options.loc[duplicate_titles, "label"] = (
    movie_options.loc[duplicate_titles, "title"]
    + " (ID: "
    + movie_options.loc[duplicate_titles, "id"].astype(str)
    + ")"
)

movie_labels = movie_options.set_index("id")["label"].to_dict()


# Movie search interface
with st.form("movie_search"):

    search_col, button_col = st.columns(
        [5, 1],
        vertical_alignment="center"
    )

    with search_col:

        selected_movie_id = st.selectbox(
            "Search for a movie",
            options=movie_options["id"].tolist(),
            format_func=lambda movie_id: movie_labels[movie_id],
            index=None,
            placeholder="Search for your favourite movie...",
            label_visibility="collapsed"
        )

    with button_col:

        discover = st.form_submit_button(
            "Discover",
            use_container_width=True
        )


# Generate recommendations
if discover:

    if selected_movie_id is None:

        st.warning("Please select a movie first.")

    else:

        st.session_state["selected_movie_id"] = (
            selected_movie_id
        )

        st.session_state["selected_title"] = (
            movie_labels[selected_movie_id]
        )

# Cache recommendation rankings
@st.cache_data(max_entries=256, show_spinner=False)
def get_ranked_recommendations(movie_id):

    return recommend(
        movie_id,
        movies,
        vectors,
        top_n=20
    )

# Automatically update recommendations
if "selected_movie_id" in st.session_state:

    active_movie_id = st.session_state[
        "selected_movie_id"
    ]

    ranked_movies = get_ranked_recommendations(
        active_movie_id
    )

    st.session_state["recommendations"] = (
        ranked_movies.head(top_n).copy()
    )

# Display recommendations
if "recommendations" in st.session_state:

    recommendations = st.session_state["recommendations"]
       
    # Collect selected and recommended movie IDs
    movie_ids = [
        st.session_state["selected_movie_id"]
    ] + recommendations["id"].tolist()

    # Retrieve movie information concurrently
    with st.spinner("Loading film information..."):

        st.session_state["tmdb_render_batch"] = (
            fetch_multiple_movies(movie_ids)
        )

    # Cinematic hero banner
    render_hero_banner(
        movie_id=st.session_state["selected_movie_id"],
        movie_title=st.session_state["selected_title"]
    )

    # Recommendation heading
    heading_col, count_col = st.columns([4, 1])

    with heading_col:

        st.subheader("More like this")

        st.caption(
            "Inspired by "
            + st.session_state["selected_title"]
        )

    with count_col:

        st.caption(
            f"{len(recommendations)} films"
        )


    if recommendations.empty:

        st.info("No similar movies were found.")

# Movie grid
    for start in range(0, len(recommendations), 5):

        batch = recommendations.iloc[start:start + 5]

        columns = st.columns(5)

        for column, (_, movie) in zip(
            columns,
            batch.iterrows()
        ):

            with column:

                render_movie_card(
                    movie,
                    show_scores=show_scores
                )

                if show_explanations:

                    render_explanation(
                        selected_movie_id=st.session_state[
                            "selected_movie_id"
                        ],
                        recommended_movie_id=int(movie["id"])
                    )

# Footer
st.divider()

st.caption(
    "NOIR © 2026 | Python · Scikit-learn · Streamlit"
)
