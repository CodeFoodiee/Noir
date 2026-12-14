# N O I R. — API Reference

**API version:** 2.0.0 · REST / JSON · v2 pre-release

[Project README](../README.md) · [System architecture](ARCHITECTURE.md) · [Machine learning](MACHINE_LEARNING.md)

This reference describes the current FastAPI implementation. Examples illustrate response shapes, not captured live responses; movie metadata and ranking scores may vary.

## 1. Service URLs

| Resource | Local | Production |
|---|---|---|
| Service root | `http://localhost:8000` | `https://noir-api-i7sp.onrender.com` |
| API base | `http://localhost:8000/api` | `https://noir-api-i7sp.onrender.com/api` |
| Swagger UI | `/docs` | [Swagger UI](https://noir-api-i7sp.onrender.com/docs) |
| ReDoc | `/redoc` | [ReDoc](https://noir-api-i7sp.onrender.com/redoc) |
| OpenAPI | `/openapi.json` | [OpenAPI JSON](https://noir-api-i7sp.onrender.com/openapi.json) |

All eight application endpoints use GET. There is no user authentication or API key requirement in the Noir routes. The TMDB bearer token is held by the backend and must never be included in client code. Use HTTPS in production. CORS is a browser access policy, not authentication.

The route handlers return dictionaries without explicit response models; consult this reference and source code for response shapes rather than relying exclusively on generated OpenAPI schemas.

## 2. Endpoint summary

| Method | Path (relative to service root) | Purpose |
|---|---|---|
| GET | `/` | Service identity |
| GET | `/api/health` | Model readiness and deployment revision |
| GET | `/api/movies` | Full local catalogue |
| GET | `/api/movies/search` | Literal title search |
| GET | `/api/movies/{movie_id}` | Live movie details |
| GET | `/api/recommendations/{movie_id}` | Ranked content-based recommendations |
| GET | `/api/explanations/{movie_id}/{recommended_id}` | Shared metadata features |
| GET | `/api/discover/{movie_id}` | Combined ranked and enriched results |

All path movie IDs must be integers from 1 through 2,147,483,647 inclusive. They identify TMDB movies within the relevant local dataset or metadata file. Invalid path values produce HTTP 422. Recommendation counts are upper bounds, not guaranteed result counts.

## 3. Service information

### GET `/`

```bash
curl -fsS http://localhost:8000/
```

HTTP 200:

```json
{
  "name": "NOIR",
  "version": "2.0.0",
  "message": "Every great film leads to another."
}
```

### GET `/api/health`

```bash
curl -fsS https://noir-api-i7sp.onrender.com/api/health
```

Illustrative local response (HTTP 200):

```json
{
  "status": "healthy",
  "service": "Noir API",
  "movies_loaded": 4803,
  "commit": "local"
}
```

`movies_loaded` reports the actual loaded catalogue size. Models are loaded during application startup. `commit` reports the `RENDER_GIT_COMMIT` environment variable or `local` if it is absent. Deployment automation can compare it against the expected Git commit SHA and require a positive movie count. The endpoint itself returns `healthy` after successful handler execution; it does not independently check TMDB availability, frontend readiness, or a minimum movie count. It is exempt from application rate limiting.

## 4. Movie catalogue and search

### GET `/api/movies`

Returns all local movie IDs and titles sorted by title. No pagination or query parameters are implemented.

```bash
curl -fsS http://localhost:8000/api/movies
```

Illustrative response shape using a shortened hypothetical catalogue:

```json
{
  "total": 2,
  "movies": [
    {"id": 157336, "title": "Interstellar"},
    {"id": 286217, "title": "The Martian"}
  ]
}
```

`total` is the full catalogue size; the real response includes all rows. Prefer search for interactive suggestions.

### GET `/api/movies/search`

| Parameter | Type | Required | Default | Constraint |
|---|---|---|---|---|
| `q` | string | Yes | — | 1–200 characters before trimming; nonblank after trimming |
| `limit` | integer | No | 10 | 1–50 |

```bash
curl -fsS -G http://localhost:8000/api/movies/search \
  --data-urlencode 'q=Interstellar' \
  --data-urlencode 'limit=10'
```

Illustrative HTTP 200:

```json
{
  "query": "Interstellar",
  "total": 1,
  "movies": [{"id": 157336, "title": "Interstellar"}]
}
```

Matching is case-insensitive, literal substring matching (not regular expressions), with surrounding whitespace trimmed. Results are alphabetically sorted. `total` counts all matches before applying `limit`. No matches returns HTTP 200 with `total: 0` and `movies: []`. Blank or invalid queries return 422. This searches the trained catalogue, not TMDB's entire live catalogue.

## 5. Movie metadata

### GET `/api/movies/{movie_id}`

```bash
curl -fsS http://localhost:8000/api/movies/157336
```

Illustrative HTTP 200 (metadata values are examples, not a live snapshot):

```json
{
  "id": 157336,
  "title": "Interstellar",
  "poster": null,
  "backdrop": null,
  "overview": "Example overview",
  "rating": 8.5,
  "release_date": "2014-11-05",
  "runtime": 169,
  "genres": ["Adventure", "Science Fiction"]
}
```

| Field | Meaning |
|---|---|
| `id` | Integer movie identifier |
| `title` | TMDB title; may be null |
| `poster` | Full TMDB w500 image URL or null |
| `backdrop` | Full TMDB w1280 image URL or null |
| `overview` | Description; defaults to empty string if absent |
| `rating` | TMDB vote average, not recommendation similarity; may be null |
| `release_date` | Date string; defaults to empty string if absent |
| `runtime` | Minutes; may be null |
| `genres` | Array of genre names |

Metadata is passed through without an explicit response model; clients should tolerate absent upstream values represented as null. A missing local movie returns 404. A known local movie with unavailable TMDB details returns 503, including when TMDB reports a missing record or a temporary upstream limit. Missing artwork alone does not cause 503.

## 6. Recommendations

### GET `/api/recommendations/{movie_id}`

| Parameter | Type | Default | Constraint |
|---|---|---|---|
| `top_n` | integer | 5 | 1–40 |

```bash
curl -fsS 'http://localhost:8000/api/recommendations/157336?top_n=1'
```

Illustrative HTTP 200:

```json
{
  "selected_movie": {"id": 157336, "title": "Interstellar"},
  "total": 1,
  "recommendations": [
    {"id": 686, "title": "Contact", "similarity_score": 0.157}
  ]
}
```

Results are sorted by descending cosine similarity. The selected movie and nonpositive matches are excluded. `total` counts returned recommendations, which may be fewer than requested, including zero. Rankings are computed from stored vectors and cached for up to 256 selected movies, each with up to 40 ranked matches. This endpoint does not fetch live TMDB metadata. Similarity is not probability, confidence or prediction accuracy. Unknown local movie IDs return 404.

## 7. Explainability

### GET `/api/explanations/{movie_id}/{recommended_id}`

```bash
curl -fsS http://localhost:8000/api/explanations/157336/686
```

Illustrative HTTP 200 (shared features are examples):

```json
{
  "selected_movie_id": 157336,
  "recommended_movie_id": 686,
  "explanation": {
    "genres": ["Science Fiction"],
    "cast": [],
    "directors": [],
    "keywords": []
  }
}
```

Each feature is a sorted list of shared values from `data/movie_metadata.json`. Empty lists are valid. Both IDs must have nonempty metadata records, otherwise the endpoint returns 404 with `Movie metadata not found.` The endpoint does not require the second movie to appear in a ranking, and does not validate the pair against the catalogue separately. Explanations are descriptive intersections, not mathematical attribution of TF-IDF weights.

## 8. Combined discovery

### GET `/api/discover/{movie_id}`

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `top_n` | integer | 5 | 1–40 ranked results |
| `include_explanations` | boolean | true | Include shared metadata explanation per recommendation |
| `include_selected_details` | boolean | true | Fetch selected movie metadata with recommendations |

```bash
curl -fsS 'http://localhost:8000/api/discover/157336?top_n=1&include_explanations=true&include_selected_details=false'
```

Illustrative HTTP 200 showing partial metadata availability:

```json
{
  "selected_movie": {
    "id": 157336,
    "title": "Interstellar",
    "details": null
  },
  "total": 1,
  "recommendations": [
    {
      "id": 686,
      "title": "Contact",
      "similarity_score": 0.157,
      "details": null,
      "explanation": {
        "genres": ["Science Fiction"],
        "cast": [],
        "directors": [],
        "keywords": []
      }
    }
  ]
}
```

`details`, when present as an object, has the same fields as the movie metadata endpoint. When `include_selected_details=false`, selected `details` remains present and null in the normal case. Recommendation details are fetched regardless of that flag. When `include_explanations=false`, the `explanation` key is omitted entirely; when enabled it may be null if local explanation metadata is missing. Upstream metadata failures can yield null details while preserving ranked results and HTTP 200. Unknown selected movie IDs return 404. Unexpected exceptions can still fail the request.

The frontend requests selected movie details independently and passes `include_selected_details=false` to discovery, allowing progressive hero rendering. Explanation and score visibility are presentation preferences; the frontend currently requests explanations even when hidden.

## 9. Errors and validation

| Status | Meaning | Handling |
|---|---|---|
| 200 | Successful response, possibly empty or partially enriched | Inspect `total` and nullable fields |
| 404 | Unknown movie or missing explanation metadata | Select another known ID or handle unavailable explanation |
| 405 | Unsupported HTTP method | Use GET |
| 422 | Invalid query or path parameter | Correct the input before retrying |
| 429 | Noir application rate limit | Respect `Retry-After` |
| 500 | Unexpected backend exception | Show a generic message and retry conservatively |
| 503 | Movie details unavailable | Retry later or show a metadata fallback |

Explicit application errors use a `detail` string, for example:

```json
{"detail": "Movie not found."}
```

Other exact application messages:

- 404 explanation: `Movie metadata not found.`
- 422 whitespace-only search: `Search query cannot be empty.`
- 429: `Too many requests. Please try again later.`
- 503: `Movie information temporarily unavailable.`
- 500: `An unexpected server error occurred. Please try again later.`

Framework validation errors generally use a `detail` array with structured validation issues (location, message, type and potentially input/context). Clients must support both forms; do not assume every error contains a string. Hosting gateways may return non-JSON errors. The global 500 handler returns a generic message without exception details, with `Cache-Control: no-store`, security headers and an allowed origin header when applicable.

## 10. Rate limits

Sliding 60-second windows keyed by the request client host and route category:

| Category | Requests per 60 seconds |
|---|---:|
| Search | 120 |
| Discovery | 20 |
| Movie details | 60 |
| Recommendations | 60 |
| Explanations | 60 |
| Catalogue | 10 |
| Other `/api/` paths | 60 |
| Health, root and OPTIONS | Exempt |

Successful passage through the limiter adds `X-RateLimit-Limit` and `X-RateLimit-Remaining` to downstream responses. A rejected request returns 429 and also includes `Retry-After` (integer seconds). These headers are exposed through CORS. Do not assume they exist on every error, health response or proxy-generated response.

The history cache supports up to 10,000 keys per process; it is not durable or distributed. The deployed proxy may cause multiple visitors to share an observed client host and quota. True per-public-IP enforcement has not been established. TMDB also has independent limits; its 429 response activates a backend cooldown (numeric Retry-After or default 60 seconds), rather than necessarily returning 429 to the Noir client.

## 11. Configuration and browser integration

Backend environment (root `.env` locally):

```dotenv
APP_ENV=development
TMDB_ACCESS_TOKEN=your_read_access_token
```

`APP_ENV` supports `development` and `production`. Development defaults to localhost and 127.0.0.1 origins on ports 5173 and 4173 when no explicit origins are supplied. Production requires a nonempty `CORS_ORIGINS` list and TMDB token. Origins are comma-separated and normalized for whitespace and trailing slashes; wildcard `*` is rejected. Explicit origins replace the development defaults.

CORS allows GET, Content-Type and no credentialed cross-origin requests. Preflight OPTIONS is handled by CORS and bypasses the rate limiter. Direct non-browser calls are not blocked by CORS.

Frontend `frontend/.env.local` example:

```dotenv
VITE_API_URL=http://localhost:8000/api
```

Production uses `https://noir-api-i7sp.onrender.com/api`. The Axios client trims trailing slashes, uses a 60-second timeout and sends `Content-Type: application/json`. Development falls back to localhost; a missing production API URL throws an error when the client module initializes. Vite variables are public build-time configuration, never secrets.

## 12. Integration examples

### Python (requests)

```python
import requests

base = "https://noir-api-i7sp.onrender.com/api"
response = requests.get(
    f"{base}/discover/157336",
    params={"top_n": 5, "include_selected_details": "false"},
    timeout=60,
)
if response.status_code == 429:
    print("Retry after", response.headers.get("Retry-After", "unknown"), "seconds")
else:
    response.raise_for_status()
    for movie in response.json()["recommendations"]:
        print(movie["title"], movie["similarity_score"])
```

### JavaScript (browser Fetch)

```javascript
const base = "https://noir-api-i7sp.onrender.com/api";
const controller = new AbortController();
const timer = setTimeout(() => controller.abort(), 60000);
try {
  const query = new URLSearchParams({ q: "Interstellar", limit: "10" });
  const response = await fetch(`${base}/movies/search?${query}`, {
    signal: controller.signal,
  });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  console.log(data.movies);
} finally {
  clearTimeout(timer);
}
```

Browser examples require an allowed origin. The service is not configured as a universally accessible cross-origin API.

### Existing React service

`frontend/src/services/api.js` exports `searchMovies(query, signal)`, `getMovieDetails(movieId, signal)`, `discoverMovie(movieId, topN = 5, includeExplanations = true, signal, includeSelectedDetails = true)`, `checkHealth()` and the configured Axios instance. Search requests ask for 10 results. The first three helpers accept cancellation signals. No automatic client retry interceptor is implemented in this module.

## 13. Operational considerations

- A cold Render instance can take substantially longer to respond than a warm instance; the frontend timeout is not a service-level guarantee.
- TMDB successful metadata cache: 1,024 entries, 24-hour TTL. Connection failures are cached for 30 seconds and upstream 404/410 for one hour. Other failures are not universally cached.
- The process-wide semaphore permits eight concurrent upstream fetches. Batch workers reuse HTTP sessions; shared in-flight requests reduce duplicate fetches. Per-attempt connect/read timeouts are 5/10 seconds, with up to two configured retries; total discovery time can exceed any individual timeout.
- Prefer the combined endpoint when ranked results and enrichment are needed; avoid repeated full-catalogue requests and retry storms.
- These are implementation-specific contracts for the current v2 branch, not a guarantee of public API stability or availability. No formal API version prefix is currently used.

## 14. Source of truth

- [`backend/main.py`](../backend/main.py): routes, lifecycle and CORS middleware.
- [`backend/config.py`](../backend/config.py): environment validation.
- [`backend/error_handlers.py`](../backend/error_handlers.py): generic error response.
- [`backend/middleware/rate_limit.py`](../backend/middleware/rate_limit.py): rate limits.
- [`backend/services/tmdb.py`](../backend/services/tmdb.py): metadata fetching and caching.
- [`backend/services/explainer.py`](../backend/services/explainer.py): explanations.
- [`src/recommender.py`](../src/recommender.py): ranking.
- [`frontend/src/services/api.js`](../frontend/src/services/api.js): client integration.

The Movie Database (TMDB) provides movie metadata and artwork. This product uses the TMDB API but is not endorsed or certified by TMDB.
