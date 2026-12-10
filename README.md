<div align="center">

# N O I R.

### Cinema beyond the ordinary.

A cinematic, explainable movie recommendation system powered by machine learning.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![Version](https://img.shields.io/badge/Version-2.0--development-D4AF37)

</div>

---

## Overview

Noir is a content-based movie discovery platform that recommends films using their descriptions, genres, keywords, cast and directors.

Version 2 separates the machine learning and API layer from the presentation layer, replacing the original Streamlit interface with React and FastAPI. It combines natural language processing, explainable recommendations and a cinematic black-and-gold interface.

> **Development status:** This branch contains Noir v2 in active development. For the original stable Streamlit version, use the [`v1.0.0` tag](https://github.com/CodeFoodiee/Noir/tree/v1.0.0).

## Features

- Content-based recommendations across approximately 4,800 movies.
- TF-IDF vectorization and cosine similarity ranking.
- Live movie search with debounced suggestions.
- Cinematic hero banners and a 1.5-second search transition.
- Adjustable recommendation count (5–20).
- Optional similarity scores and metadata-based explanations.
- TMDB posters, backdrops, ratings, genres and movie descriptions.
- Concurrent metadata requests, retry handling and server-side caching.
- Fallbacks for unavailable movie artwork and metadata.
- Dedicated About page and TMDB attribution.
- Automated backend and recommendation engine tests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and machine learning |
| FastAPI / Uvicorn | REST API and application server |
| React / Vite | Frontend and build tooling |
| Motion | Interface animations |
| Axios | Frontend HTTP requests |
| Lucide React | Interface icons |
| Pandas / NumPy / SciPy | Data processing and numerical operations |
| Scikit-learn | TF-IDF and cosine similarity |
| PyArrow | Loading serialized movie data |
| Requests / urllib3 | TMDB integration and retries |
| cachetools | Server-side metadata caching |
| python-dotenv | Environment configuration |
| Pytest | Automated testing |
| Jupyter | Model development notebooks |

## System Architecture

```mermaid
flowchart TD
    A[TMDB Movie Dataset] --> B[Preprocessing and Feature Engineering]
    B --> C[TF-IDF Vectorization]
    C --> D[Serialized Models and Movie Metadata]
    D --> E[Recommendation Engine]
    F[React Interface] <-->|REST API / JSON| G[FastAPI]
    G --> E
    G --> H[Metadata Explanation Service]
    D --> H
    G --> I[TMDB Service]
    I --> J[TMDB API]
    I --> K[Server-side TTL Cache]
```

The frontend never needs the TMDB access token. FastAPI handles model loading, recommendation ranking, explanations and external movie metadata requests.

## Recommendation Algorithm

Noir combines movie descriptions, genres, keywords, cast and directors into text-based movie representations.

TF-IDF converts these representations into sparse numerical vectors. Cosine similarity measures how closely each movie matches the selected film. The engine excludes the selected movie and ranks the remaining positive-similarity matches.

The trained artifacts are loaded at runtime; retraining is not necessary for normal use.

## Explainability

Noir generates metadata-based explanations by identifying shared:

- Genres
- Actors
- Directors
- Keywords

These explanations describe common movie characteristics. They do not represent exact mathematical contributions to the similarity score, and similarity scores are not probabilities of enjoyment.

## Performance

- Sparse TF-IDF matrices and on-demand cosine similarity.
- Cached recommendation rankings and metadata explanations.
- Debounced frontend movie search.
- Concurrent TMDB requests (up to four workers).
- Thread-safe metadata cache with a 24-hour TTL and up to 256 entries per process.
- HTTP retries and bounded request timeouts.
- Lazy-loaded recommendation posters.

Performance depends on the local environment, network and cache state. No controlled v2 performance benchmark is claimed.

## Project Structure

```text
Noir/
├── backend/
│   ├── services/
│   │   ├── __init__.py
│   │   ├── explainer.py
│   │   └── tmdb.py
│   ├── __init__.py
│   └── main.py
├── data/
│   ├── movie_metadata.json
│   ├── processed_movies.csv
│   ├── tmdb_5000_credits.csv
│   └── tmdb_5000_movies.csv
├── docs/
│   └── screenshots/
├── frontend/
│   ├── public/
│   │   ├── noir.svg
│   │   └── tmdb-logo.svg
│   ├── src/
│   │   ├── components/
│   │   │   ├── About.jsx
│   │   │   ├── Explanation.jsx
│   │   │   ├── Footer.jsx
│   │   │   ├── HeroBanner.jsx
│   │   │   ├── MovieCard.jsx
│   │   │   ├── Navbar.jsx
│   │   │   ├── SearchBar.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── hooks/
│   │   │   └── useDebounce.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── styles/
│   │   │   ├── about.css
│   │   │   ├── animations.css
│   │   │   └── global.css
│   │   ├── App.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .gitignore
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── README.md
│   └── vite.config.js
├── models/
│   ├── movies.pkl
│   ├── tfidf.pkl
│   └── vectors.pkl
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_preprocessing.ipynb
│   ├── 03_recommendation_engine.ipynb
│   └── 04_explainable_recommendations.ipynb
├── src/
│   ├── __init__.py
│   └── recommender.py
├── tests/
│   ├── test_api.py
│   ├── test_explainer.py
│   ├── test_recommender.py
│   └── test_tmdb.py
├── .env.example
├── .gitignore
├── requirements-dev.txt
├── requirements.txt
└── README.md
```

This describes the intended cleaned v2 layout. Local environments, credentials, dependency folders and generated builds are excluded from Git.

## Local Installation (v2)

### Prerequisites

- Git
- Python 3.14 (development and clean-environment tests used Python 3.14.2)
- Node.js and npm compatible with the project's installed Vite version
- A [TMDB API Read Access Token](https://www.themoviedb.org/settings/api) for live movie metadata

### 1. Clone the v2 branch

```bash
git clone --branch development/v2 https://github.com/CodeFoodiee/Noir.git Noir-v2
cd Noir-v2
```

### 2. Set up Python

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Use Python 3.14 if your default interpreter is a different version. PyArrow is an explicit runtime dependency required by the serialized movie data; Streamlit is not required.

### 3. Configure TMDB

Copy `.env.example` to `.env` in the project root:

```bash
cp .env.example .env
```

On Windows PowerShell, use `Copy-Item .env.example .env`.

Set the following variable in `.env` with your own API Read Access Token:

```dotenv
TMDB_ACCESS_TOKEN=your_read_access_token
```

Never commit `.env` or put the token in frontend code or Vite environment variables.

### 4. Start the backend

From the repository root, using the virtual environment:

```bash
python -m uvicorn backend.main:app --reload
```

On Windows, if the environment is not activated, use `.\.venv\Scripts\python.exe` in place of `python`.

- API: http://localhost:8000
- Health check: http://localhost:8000/api/health
- Interactive API documentation: http://localhost:8000/docs

### 5. Start the frontend

Open a second terminal in the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 in your browser. Keep both servers running.

By default, the frontend uses `http://localhost:8000/api`. If needed, set `VITE_API_URL` in `frontend/.env.local` to a different API base URL and restart Vite. The backend must allow the frontend origin through CORS.

See [frontend documentation](frontend/README.md) for more details.

## API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/api/health` | Service and model readiness |
| GET | `/api/movies` | Movie catalogue |
| GET | `/api/movies/search?q=Interstellar&limit=10` | Search movie titles |
| GET | `/api/movies/{movie_id}` | TMDB movie details |
| GET | `/api/recommendations/{movie_id}?top_n=5` | Ranked recommendations |
| GET | `/api/explanations/{movie_id}/{recommended_id}` | Shared metadata features |
| GET | `/api/discover/{movie_id}?top_n=5&include_explanations=true` | Combined discovery response |

`top_n` supports values from 1 to 20; the frontend offers 5, 10, 15 and 20.

Example:

```bash
curl 'http://localhost:8000/api/discover/157336?top_n=5&include_explanations=true'
```

The combined endpoint returns the selected movie, recommendation count and ranked recommendations, with TMDB details and optional explanations. Unavailable external metadata may be returned as `null`.

For exact schemas and validation rules, consult the running API's `/docs` page.

## Testing

From the repository root with the Python virtual environment active:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
python -m pip check
```

The current backend suite passed **36 tests** in a separate Python 3.14 environment without Streamlit during local development:

| Area | Tests |
|---|---:|
| FastAPI endpoints | 17 |
| Recommendation engine | 7 |
| Explainability | 4 |
| TMDB service | 8 |
| **Total** | **36** |

TMDB service tests mock external HTTP requests.

Frontend checks:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

The backend test result is a recorded local result, not a claim of passing CI or completed frontend acceptance testing.

## Dataset and Model Development

Noir uses the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata).

The notebooks document exploration, preprocessing, recommendation engine development and explainability. The original CSVs belong in `data/` when reproducing model development. Review the dataset's applicable terms before redistributing it.

Only load trusted pickle artifacts; unpickling untrusted data can execute arbitrary code.

## Screenshots

Updated v2 screenshots will be added after the responsive layout and final UI checks. The original v1 screenshots are available in the [v1.0.0 documentation](https://github.com/CodeFoodiee/Noir/tree/v1.0.0).

## Running the Original Noir v1.0

The original Streamlit application is preserved under the `v1.0.0` release tag. Clone it into a separate directory to keep its code, credentials and dependencies independent from v2.

```bash
git clone --branch v1.0.0 https://github.com/CodeFoodiee/Noir.git Noir-v1
cd Noir-v1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
```

Add your own TMDB API Read Access Token using the original secrets template, then run:

```bash
python -m streamlit run app.py
```

The commands above use macOS/Linux syntax. Refer to the original README for version-specific instructions. A fresh v1 installation has not yet been revalidated as part of the v2 cleanup.

| Reference | Purpose |
|---|---|
| `main` | Original stable application during v2 development |
| `v1.0.0` | Original versioned Streamlit release |
| `development/v2` | React + FastAPI development |

## Current Limitations

- Recommendations are content-based rather than personalized through viewing history.
- The dataset does not contain all recent films.
- Live metadata availability depends on TMDB.
- No user accounts or watchlists.
- Responsive layout, production configuration and deployment validation remain in development.

## Roadmap

- Mobile responsiveness and accessibility.
- Frontend performance optimization and final testing.
- Production configuration and deployment.
- Official v2 release.
- Future personalization: accounts, watchlists, ratings and viewing history.
- Collaborative filtering, hybrid recommendations and natural language discovery.

## Attribution

<a href="https://www.themoviedb.org">
    <img src="frontend/public/tmdb-logo.svg" alt="The Movie Database" width="100">
</a>

This product uses the TMDB API but is not endorsed or certified by TMDB.

<div align="center">

  <h2>N O I R.</h2>

  <p><i>Every great film leads to another.</i></p>

  <p>Designed &amp; developed by Deepesh.</p>

</div>
