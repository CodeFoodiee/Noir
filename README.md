
<div align="center">

# N O I R.

### Cinema beyond the ordinary.

A cinematic, explainable movie recommendation system
powered by machine learning.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Version](https://img.shields.io/badge/Version-1.0.0-D4AF37)

</div>

---

## Overview

Noir is a content-based movie discovery platform
that recommends films based on their descriptions,
genres, keywords, cast and directors.

It combines natural language processing, machine
learning and a cinematic user interface to provide
an interactive movie discovery experience.

## Screenshots

### Movie Discovery

![Noir Homepage](docs/screenshots/home.png)

### Movie Recommendations

![Recommendations](docs/screenshots/recommendations.png)

### Explainable Recommendations

![Explainability](docs/screenshots/explainability.png)

## Features

- Content-based movie recommendations
- Approximately 4,800 movies
- TF-IDF text vectorization
- Cosine similarity ranking
- Explainable recommendations
- Interactive movie search
- Cinematic hero banners
- Dynamic recommendation count
- TMDB API integration
- Movie posters, ratings and descriptions
- Concurrent API requests
- Session-based API caching
- API error handling and fallback posters
- Automated testing

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Programming language |
| Pandas | Data preprocessing |
| NumPy | Numerical operations |
| Scikit-learn | Recommendation engine |
| SciPy | Sparse matrices |
| Streamlit | Frontend |
| TMDB API | Movie information |
| Requests | REST API integration |
| Pytest | Automated testing |

## System Architecture

```mermaid
flowchart TD
    A[TMDB Movie Dataset] --> B[Data Preprocessing]
    B --> C[Feature Engineering]
    C --> D[TF-IDF Vectorization]
    D --> E[Sparse Movie Vectors]
    E --> F[Cosine Similarity]
    G[User Movie Selection] --> F
    F --> H[Ranked Recommendations]
    H --> I[Metadata Explanation Engine]
    H --> J[TMDB API]
    J --> K[Concurrent Requests and Cache]
    I --> L[Streamlit Interface]
    K --> L
```

## Recommendation Algorithm

Noir combines movie descriptions, genres,
keywords, cast and directors into text-based
movie representations.

These representations are converted into
numerical vectors using TF-IDF.

Cosine similarity measures the similarity
between the selected movie and other movies.

The highest-ranking movies are returned
as recommendations.

## Explainability

Noir generates metadata-based explanations
by identifying shared:

- Genres
- Actors
- Directors
- Keywords

These explanations help users understand
the characteristics shared by recommended
movies.

They do not represent exact mathematical
contributions to the similarity score.

## Performance Optimization

Noir implements:

- Sparse TF-IDF matrices
- On-demand cosine similarity
- Cached recommendation rankings
- Concurrent API requests
- Session-based movie metadata caching
- Lazy-loaded movie posters

### Observed API Loading Times

| Scenario | Movie IDs | Loading Time |
|----------|-----------|--------------|
| Initial loading | 21 | 3.509 seconds |
| Cached loading | 6 | Under 0.001 seconds |

These measurements were observed during local
development. The requests involved different
numbers of movie IDs and are not a controlled
before-and-after benchmark.

## Project Structure

```text
Noir/
├── .streamlit/
├── assets/
├── data/
├── docs/
├── models/
├── notebooks/
├── src/
│   ├── components.py
│   ├── explainer.py
│   ├── recommender.py
│   └── tmdb_api.py
├── tests/
├── app.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Local Installation

Clone the repository:

```bash
git clone https://github.com/CodeFoodiee/Noir.git
cd Noir
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your secrets configuration:

```bash
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
```

Add your own TMDB API Read Access Token to
`.streamlit/secrets.toml`.

Run Noir:

```bash
python -m streamlit run app.py
```

## Testing

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run automated tests:

```bash
python -m pytest tests/ -v
```

## Dataset

This project uses the TMDB 5000 Movie Dataset.

Dataset:
https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata

Download the original CSV files into the
`data/` directory to reproduce preprocessing
and model development using the notebooks.

## Current Limitations

- Recommendations are content-based.
- No user accounts or viewing history.
- The dataset does not contain all recent movies.
- Movie information availability depends on TMDB.
- Similarity scores are not enjoyment probabilities.

## Future Roadmap

- User accounts
- Personal watchlists
- Viewing history
- User ratings
- Collaborative filtering
- Hybrid recommendation engine
- Natural language movie discovery

## Attribution

<a href="https://www.themoviedb.org">
    <img src="assets/tmdb-logo.svg" alt="TMDB Logo" width="100">
</a>

This product uses the TMDB API but is not endorsed or certified by TMDB.

<div align="center">

  <h2>N O I R.</h2>

  <p><i>Every great film leads to another.</i></p>

</div>
