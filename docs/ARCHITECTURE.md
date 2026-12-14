# Noir v2 — System Architecture

> Cinema beyond the ordinary. Technical architecture of the React + FastAPI edition.

[Return to README](../README.md) · [Live application](https://noir-psi-five.vercel.app/) · [API documentation](https://noir-api-i7sp.onrender.com/docs)

## 1. Overview

Noir is a content-based movie discovery application. Version 2 separates presentation, recommendation computation and external metadata retrieval. The browser communicates with a stateless HTTP API (with process-local caches and rate-limit state); no database or user account service is required. The deployed catalogue was observed to contain 4,803 films. Live metadata enriches existing recommendations rather than determining their rank.

```mermaid
flowchart TD
    U[Browser] --> F[React frontend on Vercel]
    F -->|HTTPS JSON| A[FastAPI on Render]
    F -->|Artwork| CDN[TMDB image CDN]
    A --> M[Security headers, CORS and rate limiting]
    M --> R[API routes]
    R --> E[Recommendation engine]
    R --> X[Explanation service]
    R --> T[TMDB metadata service]
    E --> P[Movie table and sparse vectors]
    X --> J[Local movie metadata JSON]
    T --> C[Process-local caches and concurrency controls]
    T -->|Bearer-authenticated GET| API[TMDB API]
```

## 2. Component responsibilities

| Layer | Repository location | Responsibility |
|---|---|---|
| Presentation | `frontend/src/App.jsx`, `frontend/src/components/` | Navigation, search, preferences, discovery and recovery UI |
| Client services | `frontend/src/services/api.js`, `frontend/src/hooks/`, `frontend/src/utils/` | HTTP calls, debouncing, network state, error mapping and retry countdown |
| API orchestration | `backend/main.py` | Lifecycle, validation, endpoints and response assembly |
| Middleware | `backend/middleware/` | Security headers and request rate limiting |
| Configuration | `backend/config.py` | Environment and allowed origins |
| Recommendation engine | `src/recommender.py` | Model loading and cosine similarity ranking |
| Explanation service | `backend/services/explainer.py` | Shared metadata attributes |
| External metadata | `backend/services/tmdb.py` | Requests, caching, retries and concurrency |
| Model artifacts | `models/` | Serialized movie table, vectors and development vectorizer |
| Offline development | `notebooks/`, `data/` | Dataset preparation and model development |
| Automation | `.github/workflows/ci.yml` | CI checks and production deployment |

## 3. Frontend architecture

### Component hierarchy

```mermaid
flowchart TD
    A[App] --> N[Navbar]
    N --> S[Persistent SearchBar]
    A --> H[Landing page]
    A --> M[Mobile search dock placeholder]
    A --> D[Discovery view]
    D --> P[Sidebar preferences]
    D --> B[HeroBanner]
    D --> E[Error and loading states]
    D --> V[ServiceNotice]
    D --> G[Recommendation grid]
    G --> C[MovieCard]
    A --> O[Lazy About page]
    A --> F[Footer]
    A --> W[NetworkStatus]
```

`App` owns the selected movie, query, recommendation count, score/explanation visibility, results, loading and error state. React Router manages `/`, `/discover/:movieId` and `/about`, enabling shareable discovery URLs, browser history and direct URL restoration. The selected movie is reconciled with the URL; invalid routes redirect to the homepage. Vercel rewrites the About and discovery paths to the SPA entry point. Navigation resets scroll position. About is loaded lazily through `Suspense`.

The search form stays mounted in one fixed layer. Three placeholders define its geometry: the landing slot, the desktop navbar slot and the mobile slot below the navbar. A media query at 768 px selects the docking destination. `getBoundingClientRect`, the Web Animations API, `ResizeObserver` and resize/scroll listeners coordinate the transition. Mode changes animate for 1,500 ms using a cubic-bezier easing; reduced-motion preferences suppress this movement. The inactive landing content is made inert.

Search suggestions invoke discovery directly on click, tap or keyboard selection. Enter without a highlighted option can select the first available result when search results are ready. Selection closes the dropdown and blurs the input. The separate Discover submit button is removed; the navbar Discover link remains. The selected movie ID drives the discovery route and subsequent API requests.

### Responsive animation ownership

- Desktop: the search docks inside the navbar, the discovery parent uses an opacity-only transition, and the sidebar retains its independent horizontal slide.
- Mobile (up to 768 px): the navbar stays fixed, with the search docking below it. Preferences and discovery content share the parent vertical and opacity transition, entering from below and exiting downwards. Independent sidebar and content entrance/exit movement is suppressed on mobile.
- The mobile preferences dropdown retains its one-second grid-row expansion and chevron rotation, with reduced-motion overrides.
- Mobile exit positioning uses horizontal insets rather than transform-based horizontal centering to avoid competing with Motion’s vertical transform. Desktop centering is preserved.

The latest animation behaviour has been manually accepted by the developer; final build and deployed regression verification remain pending.

### Request and state management

- Selected movie details and recommendations are fetched independently, allowing the hero to render progressively.
- The default recommendation count is five. Changes to the count are debounced by 300 ms.
- Discovery requests enable explanations and omit selected movie details because the hero has its own request.
- Effects use `AbortController` and check the aborted signal before updating state. Browser cancellation does not guarantee that server-side synchronous work stops.
- Existing recommendations remain visible during a count change; initial loads show up to ten skeleton cards.
- Score and explanation switches affect rendering. The discovery request still asks for explanations even when their display is disabled.
- Hero metadata is accepted only when its ID matches the selected movie.

### Recovery

API errors are normalized for presentation. A discovery rate-limit response sets a retry deadline; retries are disabled until the deadline passes. Network status is shown separately. Missing metadata is counted from recommendation entries whose `details` is absent.

The ServiceNotice retry action retrieves missing details sequentially, stops on cancellation, rate limiting, offline or network errors, and merges successful results only if the discovery object is still the original one. A ref prevents overlapping recovery operations. The selected-movie layout-effect cleanup aborts metadata recovery when selection changes, including returning home, or when the application unmounts. The identity check additionally prevents stale results from replacing cleared discovery state.

## 4. Backend architecture

FastAPI's lifespan loads `movies.pkl` and `vectors.pkl` once per process into application state. The movie table index is reset and its row count must match the vector matrix. Startup fails if loading or validation fails. Shutdown clears the ranking cache.

Middleware is registered in the order rate limiter, CORS, security headers; the latter wraps the earlier middleware for ordinary requests. A global exception handler is registered. CORS uses configured origins, permits GET, does not permit credentials, and exposes rate-limit headers. FastAPI debug mode is disabled in the inspected source.

| Endpoint | Responsibility |
|---|---|
| `GET /` | Service identity |
| `GET /api/health` | Model readiness and deployed Git revision reporting |
| `GET /api/movies` | Sorted catalogue |
| `GET /api/movies/search` | Literal, case-insensitive title matching |
| `GET /api/movies/{movie_id}` | Live movie details |
| `GET /api/recommendations/{movie_id}` | Ranked local results |
| `GET /api/explanations/{movie_id}/{recommended_id}` | Shared attributes |
| `GET /api/discover/{movie_id}` | Combined recommendations, metadata and optional explanations |

Movie identifiers are positive integers up to 2,147,483,647. Recommendation count accepts 1–40; search limit accepts 1–50 and search text accepts 1–200 characters, with whitespace-only input rejected after trimming. Invalid input returns 422; missing catalogue entries return 404. The standalone detail endpoint returns 503 when external metadata cannot be retrieved.

## 5. Recommendation engine

The offline pipeline described in the project README builds content representations from movie descriptions, genres, keywords, cast and directors, then applies TF-IDF. The runtime source loads the already-computed vectors; it does not retrain the vectorizer or verify how those vectors were generated.

For a selected movie ID:

1. Find the corresponding row in the movie table.
2. Compute cosine similarity between that row's vector and the entire vector matrix.
3. Sort scores in descending order using NumPy.
4. Exclude the selected row and all non-positive scores.
5. Return the requested number of movie IDs, titles and raw similarity scores.

The similarity formula is `cosine(a, b) = (a · b) / (||a|| × ||b||)`. Scores are not probabilities or predicted user ratings. The API caches up to 256 rankings, computing up to 40 results per selected movie and slicing that ranking for smaller requests. This avoids recomputing rankings when the count changes. The engine is content-based, not collaborative or personalized.

## 6. Explainability

The explanation service loads `data/movie_metadata.json` using a one-entry LRU cache and looks up movie IDs as strings. For each pair it computes sorted set intersections of genres, cast, directors and keywords. A separate LRU cache stores up to 1,024 pair explanations. Missing movie metadata returns `None`.

Explanations are descriptive shared characteristics, not exact feature contributions to cosine similarity. They are generated locally and do not depend on TMDB availability or a generative AI service.

## 7. TMDB integration and resilience

The backend reads `TMDB_ACCESS_TOKEN` from the environment (with a root `.env` loaded for local use). Requests use a Bearer authorization header and `language=en-US`. The browser receives metadata and image URLs, not the token. Poster URLs use `w500`; backdrop URLs use `w1280`.

### Caching and concurrency

| Mechanism | Configuration | Purpose |
|---|---|---|
| Successful movie cache | 1,024 entries, 86,400 s TTL | Reuse retrieved metadata |
| Connection failure cache | 1,024 entries, 30 s TTL | Suppress repeated timeout/connection failures |
| Negative cache | 1,024 entries, 3,600 s TTL | Suppress repeat 404/410 requests |
| Ranking cache | 256 entries, LRU | Reuse local rankings |
| Explanation cache | 1,024 entries, LRU | Reuse pair explanations |
| Metadata JSON cache | 1 entry, LRU | Avoid repeated file reads |
| Batch worker count | Up to 8 per batch invocation | Concurrent metadata retrieval |
| Global request slots | 8 per backend process | Bound simultaneous upstream retrievals |
| Slot acquisition timeout | 5 s | Avoid indefinite semaphore waits |
| Shared request wait | 15 s | Bound follower wait for same movie ID |
| Connect/read timeout | 5 s / 10 s | Bound individual HTTP operations |
| Retry policy | 2 retries, backoff factor 1 | Retry configured transient GET failures |
| Upstream cooldown | Retry-After integer seconds; default 60 s | Avoid new upstream calls after 429 |

The cache lock is an `RLock`. The single-flight registry maps a movie ID to a `Future`: one owner retrieves the movie, followers wait for the result, and the owner removes the registry entry in `finally`. Cache and registry access are locked; network I/O and follower waits occur outside the lock. Semaphore slots are released in `finally`.

Batch retrieval deduplicates movie IDs, resolves cached entries first, and partitions misses round-robin into up to eight batches. Each worker reuses one HTTP session across its batch. All batch results are collected before the discovery response is assembled; this is not a streaming API. The adapter retries GET responses with status 500, 502, 503 or 504; its retry policy also handles eligible transport errors. Upstream 429 handling is explicit and process-local, not a retry of the 429 response. HTTP-date Retry-After values are not parsed. Authentication errors are not negative-cached.

```mermaid
flowchart TD
    A[Movie metadata request] --> B{Cached outcome?}
    B -->|Yes| C[Return details or null]
    B -->|No| D{In-flight owner exists?}
    D -->|Yes| E[Wait for shared future up to 15 s]
    D -->|No| F[Acquire request slot up to 5 s]
    F --> G{Slot available and no cooldown?}
    G -->|No| H[Return null]
    G -->|Yes| I[GET TMDB movie details]
    I --> J{Response outcome}
    J -->|Success| K[Cache details]
    J -->|404 or 410| L[Negative cache]
    J -->|Connection failure| M[Short failure cache]
    J -->|429| N[Activate cooldown]
    J -->|Other handled error| H
    K --> O[Publish result and clean up]
    L --> O
    M --> O
    N --> O
    H --> O
    E --> P[Return shared result or null on timeout]
```

An expected upstream failure can leave a recommendation's `details` as `null`; ranking and local explanations remain available. The semaphore limits active retrievals rather than total queued threads. Retries, batch scheduling and waiting can extend total request duration beyond individual timeouts. Unexpected exceptions can still fail a request.

## 8. End-to-end discovery flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as React
    participant A as FastAPI
    participant R as Recommender
    participant T as TMDB service
    participant X as Explanation service
    U->>F: Select movie suggestion (instant discovery)
    par Hero metadata
        F->>A: GET /api/movies/id
        A->>T: Fetch selected movie
        T-->>A: Details or unavailable
        A-->>F: Hero response
    and Recommendations
        F->>A: GET /api/discover/id
        A->>R: Get cached or computed ranking
        R-->>A: Ranked movie IDs and scores
        A->>T: Fetch recommendation metadata batch
        T-->>A: Details or null per movie
        A->>X: Explain each ranked movie pair
        X-->>A: Shared attributes
        A-->>F: Combined discovery JSON
    end
    F-->>U: Render hero and recommendations
```

The frontend sends `include_selected_details=false` for its combined discovery request. Other clients can request selected metadata through the same endpoint. `include_explanations=false` lets API consumers omit explanation generation.

## 9. Security boundaries and rate limiting

The frontend is public and communicates with the backend over HTTPS. TMDB credentials remain on the backend. CORS is a browser access policy, not an authentication mechanism; the public API can still be called directly. Production frontend security headers were configured in `frontend/vercel.json` and verified in a deployed HTTP response. These include CSP, HSTS, frame protection, MIME sniffing protection, referrer policy, permissions policy and cross-origin opener policy.

The rate limiter uses a 60-second sliding timestamp window per `(request.client.host, endpoint category)` and a locked TTL cache of up to 10,000 keys. It excludes OPTIONS and `/api/health`. It returns HTTP 429 and Retry-After when a limit is reached and includes limit/remaining headers on limited routes.

| Category | Requests per 60 s |
|---|---:|
| Search | 120 |
| Discovery | 20 |
| Movie details | 60 |
| Recommendations | 60 |
| Explanations | 60 |
| Catalogue | 10 |
| Other API paths | 60 |
| Health | Exempt |

Production Uvicorn was configured with one worker and forwarded headers trusted only from `127.0.0.1`. Observed client addresses remained private Render proxy addresses; distinct users may share a quota. A single spoofed-header test did not establish comprehensive spoofing resistance. Do not broaden proxy trust without verifying the infrastructure's trust boundary. Cache eviction and process restarts also reset some limiting state. The implementation is not a distributed abuse-prevention system.

Serialized pickle files are trusted repository artifacts. Never deserialize untrusted replacements. No authentication, authorization or user-data storage is implemented in v2.

## 10. Deployment and CI/CD

| Service | Role |
|---|---|
| Vercel | Static frontend and production security headers |
| Render | Single-worker FastAPI service |
| GitHub Actions | Automated validation and controlled deployment |
| TMDB | External metadata API and image delivery |

The inspected workflow triggers on pushes and pull requests targeting `development/v2`. Backend validation uses Ubuntu 24.04, the pinned Python version file, pip consistency checks, pytest and pip-audit. Frontend validation uses Node 26.x, `npm ci`, ESLint, build and npm audit (high severity threshold). Deployment jobs execute only on pushes to the target branch after validation succeeds.

```mermaid
flowchart TD
    A[Push or PR to v2] --> B[Backend checks]
    A --> C[Frontend checks]
    B --> D{Both successful?}
    C --> D
    D -->|No| E[Skip deployments]
    D -->|Yes| F{Push to development/v2?}
    F -->|No| G[CI only]
    F -->|Yes| H[Render hook for tested SHA]
    H --> I[Verify revision and health]
    I -->|Failure or timeout| E
    I -->|Success| J[Vercel pull, build and deploy]
```

The revision-aware health gate uses the health endpoint’s `commit` field (from `RENDER_GIT_COMMIT`) and polls for the expected SHA, healthy status and a positive movie count. An earlier merged revision passed this production readiness check. The latest UI changes still require validation and deployment through the same gate.

GitHub repository secrets provide the Render deployment hook and Vercel token, organization ID and project ID. Keep provider-native auto-deployment disabled/disconnected to prevent bypassing CI. The configured v2 ruleset requires pull requests and backend/frontend checks; actual enforcement depends on repository plan and remains to be verified. Do not require post-merge deployment jobs on pull requests. The original `main` and `v1.0.0` are outside this workflow's branch scope.

## 11. Operational limitations and future scaling

- Render free-tier inactivity can cause cold starts, and in-memory caches are lost on restart. Production latency and concurrency capacity are not guaranteed by local benchmarks.
- The dataset is finite; current metadata enrichment does not add newly released movies to the recommendation catalogue.
- Ranking, cache, cooldown, single-flight and limiter state are process-local; adding workers or replicas multiplies those resources and quotas.
- Blocking metadata calls use threads and retries; there is no unified end-to-end request deadline or bounded global queue of all waiting work.
- Sequential metadata recovery may take time and cannot guarantee successful enrichment during an upstream outage.
- Separate backend and frontend deployments are not atomic. A health gate does not automatically roll back either service or ensure every frontend interaction works.
- Future options include verified client identity, distributed caching/rate limiting, bounded queues, observability, load testing and backward-compatible API deployment. These are proposals, not implemented features.
- Personalization, accounts, watchlists, collaborative filtering and conversational discovery belong to future versions.

## 12. Source and verification notes

This architecture reflects the supplied implementations of `frontend/src/App.jsx`, `backend/services/tmdb.py`, `backend/middleware/rate_limit.py`, `backend/services/explainer.py`, `src/recommender.py`, `backend/main.py` and `.github/workflows/ci.yml`, plus recorded deployment observations, the project’s README and the subsequent search and animation edits accepted by the developer. The final locally edited UI source has not been independently re-inspected or executed for this documentation update. Offline model training, live ruleset enforcement and full production load testing have not been independently revalidated here. This document changes no application code.

---

[Back to Noir](../README.md)
