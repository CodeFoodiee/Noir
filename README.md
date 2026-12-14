<div align="center">

# N O I R.

### Cinema beyond the ordinary.

A cinematic, explainable movie recommendation system powered by machine learning.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![Version](https://img.shields.io/badge/Version-2.0.0-D4AF37)
![CI](https://github.com/CodeFoodiee/Noir/actions/workflows/ci.yml/badge.svg?branch=development/v2)
![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?logo=vercel)
![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render&logoColor=black)

**[Live Demo](https://noir-psi-five.vercel.app/) · [API Documentation](https://noir-api-i7sp.onrender.com/docs) · [Original v1](https://github.com/CodeFoodiee/Noir/tree/v1.0.0)**

<img src="frontend/public/og-image.png" alt="Noir cinematic promotional banner" width="900">

</div>

---

## Overview

Noir is a content-based movie discovery platform that recommends films using their descriptions, genres, keywords, cast and directors.

Version 2 separates the machine learning and API layer from the presentation layer, replacing the original Streamlit interface with React and FastAPI. It combines natural language processing, explainable recommendations and a cinematic black-and-gold interface.

> **Version 2.0.0:** This edition is deployed on Vercel and Render. The release is prepared on `development/v2`; the versioned GitHub release becomes available when the `v2.0.0` tag is published. For the original stable Streamlit version, use the [`v1.0.0` tag](https://github.com/CodeFoodiee/Noir/tree/v1.0.0).

## Features

- Content-based recommendations across 4,803 movies.
- TF-IDF vectorization and cosine similarity ranking.
- Live movie search with debounced suggestions and instant discovery when a movie is selected by click, tap or keyboard.
- A full-width search field without a separate Discover submit button.
- Cinematic hero banners and a 1.5-second search transition: desktop docking inside the navbar and mobile docking below the fixed header.
- Unified mobile discovery entrance and downward exit animations, with independently animated preferences expansion and collapse.
- Adjustable recommendation count (5–40).
- Optional similarity scores and metadata-based explanations.
- TMDB posters, backdrops, ratings, genres and movie descriptions.
- Concurrent metadata requests, retry handling and server-side caching.
- Fallbacks for unavailable movie artwork and metadata.
- Dedicated About page and TMDB attribution.
- Keyboard navigation, screen-reader labels and reduced-motion support.
- Offline notifications, rate-limit countdown, error boundary and graceful metadata fallback.
- Production security headers, restricted backend CORS and request validation.
- Automated testing, dependency audits and cloud deployment through GitHub Actions.
- URL-based movie discovery with shareable links.
- Browser Back and Forward navigation.
- Selected movie restoration after page refresh.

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
| GitHub Actions | Continuous integration and deployment |
| Vercel / Render | Frontend and backend hosting |
| React Router | Client-side routing and browser history |

## System Architecture

```mermaid
flowchart TD
    A[TMDB Movie Dataset] --> B[Preprocessing and Feature Engineering]
    B --> C[TF-IDF Vectorization]
    C --> D[Serialized Models and Movie Metadata]
    D --> E[Recommendation Engine]
    F[React Interface - Vercel] <-->|HTTPS / REST API| G[FastAPI - Render]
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
- Debounced search, lazy-loaded posters and deferred About page loading.
- Up to eight concurrent TMDB requests per backend process, with session reuse and bounded request timeouts.
- Thread-safe metadata cache: 24-hour TTL, up to 1,024 entries per process.
- Temporary failure caching, negative caching, upstream rate-limit cooldown and duplicate in-flight request coalescing.

### Recorded measurements

| Scenario | Observed result |
|---|---:|
| Local API, 40 recommendations, cached (4 samples) | 3.82 ms mean |
| Local API, 40 recommendations, earlier uncached runs (3 samples) | 4.26 s mean |
| Render API, 40 recommendations, warm repeated requests (4 samples) | 144.58 ms mean |
| Render API, initial request in the same sequence | 36.43 s |
| Render metadata availability in subsequent check | 40/40 |
| Local single-worker resident memory, observed sample range | 246–259 MiB |
| Local Lighthouse homepage audit | 100 / 100 / 100 / 100 |
| Production homepage Lighthouse, desktop and mobile (2026-12-14, before the latest UI changes) | 100 / 100 / 100 / 100 each |
| Production Schema.org WebApplication validation (2026-12-14) | 0 errors, 0 warnings |

These are development observations, not controlled load tests or service-level guarantees. Cache state, upstream latency, hosting cold starts and network conditions differ between samples. The initial cloud request may include instance startup; its exact components were not isolated. Lighthouse scores are ordered as Performance, Accessibility, Best Practices and SEO. The production results are laboratory measurements from Google PageSpeed Insights before the latest search and animation changes; a repeat audit after the latest UI deployment was reported complete, but its numerical results have not been supplied. The earlier scores are retained as historical evidence only. No real-user field data was available in that report. Homepage audits do not certify whole-application accessibility or backend responsiveness. Schema validation does not establish search engine indexing.

## Project Structure

```text
Noir/
├── .github/workflows/ci.yml
├── backend/
│   ├── middleware/          # Rate limiting and security headers
│   ├── services/            # TMDB metadata and explanations
│   ├── config.py
│   ├── error_handlers.py
│   └── main.py
├── data/                    # Dataset and processed metadata
├── docs/screenshots/
├── frontend/
│   ├── public/              # Branding, SEO assets and sitemap
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── styles/
│   │   ├── utils/
│   │   ├── App.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vercel.json
│   └── vite.config.js
├── models/                  # movies.pkl, tfidf.pkl, vectors.pkl
├── notebooks/               # ML development and experiments
├── src/recommender.py
├── tests/
├── .env.example
├── .gitignore
├── .python-version
├── requirements-dev.txt
├── requirements.txt
└── README.md
```

Selected repository layout. Local environments, credentials, dependency folders and generated builds are excluded from Git.

## Local Installation (v2)

### Prerequisites

- Git
- Python 3.14 (development and clean-environment tests used Python 3.14.2)
- Node.js 26.x and npm (matching the project runtime configuration)
- A [TMDB API Read Access Token](https://www.themoviedb.org/settings/api) for live movie metadata

### 1. Clone the v2 branch

```bash
git clone --branch development/v2 https://github.com/CodeFoodiee/Noir.git Noir-v2
cd Noir-v2
```

### 2. Set up Python

macOS / Linux:

```bash
python3.14 -m venv .venv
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
APP_ENV=development
CORS_ORIGINS=http://localhost:5173,http://localhost:4173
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
| GET | `/api/health` | Service and model readiness; deployed revision reporting |
| GET | `/api/movies` | Movie catalogue |
| GET | `/api/movies/search?q=Interstellar&limit=10` | Search movie titles |
| GET | `/api/movies/{movie_id}` | TMDB movie details |
| GET | `/api/recommendations/{movie_id}?top_n=5` | Ranked recommendations |
| GET | `/api/explanations/{movie_id}/{recommended_id}` | Shared metadata features |
| GET | `/api/discover/{movie_id}?top_n=5&include_explanations=true` | Combined discovery response |

`top_n` supports integers from 1 to 40; the frontend offers 5–40 recommendations. Search accepts a non-blank query of up to 200 characters and a limit of 1–50. Discovery also accepts `include_selected_details=false` to omit the separate selected movie metadata request.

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

The backend suite recorded **80 passing tests** during local development, covering API endpoints, the recommendation engine, explainability, TMDB resilience, input validation, rate limiting and security headers. TMDB service tests mock external HTTP requests.

Frontend checks:

```bash
cd frontend
npm ci
npm run lint
npm run build
```

CI has also recorded successful backend and frontend validation runs. The production smoke test was reported as 11/11 passed, and the manual VoiceOver checklist as 12/12 passed. The URL-navigation regression checklist was also reported as 12/12 passed. The maintainer confirmed the latest UI pull request validation and deployment, followed by 10/10 passing production regression checks covering instant discovery, responsive docking, animations, navigation and recommendations. These are recorded checks rather than guarantees of complete browser or accessibility coverage.

## Deployment and CI/CD

| Component | Hosting | URL |
|---|---|---|
| React frontend | Vercel | [Live application](https://noir-psi-five.vercel.app/) |
| FastAPI backend | Render | [Health endpoint](https://noir-api-i7sp.onrender.com/api/health) |
| API reference | FastAPI | [Swagger UI](https://noir-api-i7sp.onrender.com/docs) |

```mermaid
flowchart TD
    A[Feature branch] --> B[Pull request into development/v2]
    B --> C[Backend and frontend CI]
    C --> D[Merge into development/v2]
    D --> E[Validate merged revision]
    E --> F[Trigger Render deployment]
    F --> G[Verify backend health and commit SHA]
    G --> H[Deploy frontend to Vercel]
```

The workflow runs pytest, dependency consistency checks, pip-audit, ESLint, production builds and npm vulnerability auditing. The npm audit blocks high and critical findings. Deployment jobs are restricted to pushes to `development/v2` after validation succeeds. Render uses a commit-specific deploy hook; Vercel builds and deploys production artifacts. Revision-aware health polling has successfully verified an earlier deployed revision. All four workflow jobs for the latest UI merge were reported successful by the maintainer. Verify the subsequent release-documentation merge and matching health commit before tagging.

Keep Render automatic deployments disabled and Vercel Git integration disconnected when using this workflow. Deployment credentials belong in GitHub Actions secrets, not the repository. Use feature branches and pull requests; ruleset enforcement is subject to GitHub plan availability and must be verified separately.

## Security and Resilience

- Validated API inputs, generic unexpected-error responses and per-process rate limits.
- Restricted backend CORS and seven verified production frontend security headers, including CSP and HSTS.
- TMDB access token stays on the backend; only the public API base URL is configured in the frontend.
- Bounded concurrent metadata fetches, retries, cooldowns and failure caches.
- Frontend error handling, offline status and graceful rendering when metadata is unavailable.
- Dependency audits run in CI; they do not replace comprehensive security testing.

Render proxy handling currently trusts loopback only. Public-client identification is not yet reliable across the upstream proxy chain, so visitors may share a rate-limit bucket. Do not broaden proxy trust without validating the trust boundary.

## Dataset and Model Development

Noir uses the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata).

The notebooks document exploration, preprocessing, recommendation engine development and explainability. The original CSVs belong in `data/` when reproducing model development. Review the dataset's applicable terms before redistributing it.

Only load trusted pickle artifacts; unpickling untrusted data can execute arbitrary code.


## Screenshots

### Landing Page

![Noir Landing Page](docs/screenshots/v2-homepage.webp)

### Movie Discovery

![Noir Movie Discovery](docs/screenshots/v2-discovery.webp)

### Explainable Recommendations

![Noir Explainable Recommendations](docs/screenshots/v2-explanations.webp)

<details>
<summary>Movie Search and Suggestions</summary>

![Noir Search](docs/screenshots/v2-search.webp)

</details>

<details>
<summary>About Page</summary>

![Noir About Page](docs/screenshots/v2-about.webp)

</details>

<details>
<summary>Mobile Experience</summary>

<div align="center">
  <img src="docs/screenshots/v2-mobile.webp" alt="Noir Mobile Experience" width="380">
</div>

</details>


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
| `development/v2` | React + FastAPI development and deployment |
| `v2.0.0` | Versioned React + FastAPI release (available after tag publication) |

## Current Limitations

- Recommendations are content-based rather than personalized through viewing history.
- The dataset does not contain all recent films.
- Live metadata availability depends on TMDB.
- No user accounts or watchlists.
- Render free instances may sleep when idle, causing a slow first request.
- In-memory caches and rate limits reset on process restart and are not shared across workers.
- Public-client rate limiting remains limited by proxy identification.
- No automatic cross-provider rollback or atomic deployment.
- The final Lighthouse re-audit was reported complete; its exact scores have not been recorded here. Earlier homepage audits and structured-data validation passed. Actual search engine indexing and direct-push rejection have not been independently established.
- Concurrent-user capacity has not been established by load testing.

## Roadmap

| Version | Direction |
|---|---|
| v1 | Original Streamlit-based ML application (released) |
| v2 | Cinematic React + FastAPI application, cloud hosting and CI/CD (v2.0.0 edition) |
| v3 | Accounts, watchlists, taste preferences and persistent storage |
| v4 | Hybrid recommendations, collaborative filtering and semantic embeddings |
| v5 | Conversational AI-assisted movie discovery |
| v6 | Wider ecosystem, mobile experiences and scaling |

Future versions are plans, not implemented features or promised release dates.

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
