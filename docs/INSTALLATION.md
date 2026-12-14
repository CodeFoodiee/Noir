# Noir v2 — Local Installation Guide

> Cinema beyond the ordinary.

This guide describes how to install and run the React + FastAPI edition of Noir locally. It targets `development/v2`, not the original Streamlit application on `main` or the `v1.0.0` tag.

- [Project README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Machine learning methodology](MACHINE_LEARNING.md)
- [API reference](API.md)
- [Live application](https://noir-psi-five.vercel.app)

## 1. Requirements

| Requirement | Version or purpose |
|---|---|
| Git | Repository access |
| Python | 3.14.2 (`.python-version`) |
| Node.js | 26.x (`frontend/package.json`) |
| npm | Compatible with the selected Node.js installation |
| TMDB API Read Access Token | Live movie details and artwork |
| Repository access | Required while Noir is private |

Use native builds of Python and Node for your machine's architecture. Verify the installed tools before proceeding:

```bash
git --version
python3 --version
node --version
npm --version
```

On Windows, use `py -3.14 --version` to check Python. Confirm the patch version is 3.14.2. If using a version manager, select the repository's pinned Python version and Node 26.x before installing dependencies.

The commands below are intended for macOS/Linux shells and Windows PowerShell. Development was performed on macOS and backend CI uses Linux; a fresh installation on every listed platform has not been independently validated.

## 2. Clone the repository

Authenticate with GitHub using an account with access to the private repository. Do not embed credentials in clone URLs.

```bash
git clone --branch development/v2 https://github.com/CodeFoodiee/Noir.git Noir-v2
cd Noir-v2
git branch --show-current
```

Expected branch: `development/v2`.

If you already have a v1 checkout, keep v2 in a separate directory. Do not overwrite v1's environment or configuration.

## 3. Install backend dependencies

Create a dedicated virtual environment from the repository root.

### macOS and Linux

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

If your verified Python 3.14.2 executable is named `python3` instead, use it in the first command.

### Windows PowerShell

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Optional activation:

```powershell
.\.venv\Scripts\Activate.ps1
```

If execution policy blocks activation, use the virtual environment executable directly rather than weakening system policy. Throughout this guide, substitute `.\.venv\Scripts\python.exe` for `python` on Windows when the environment is not activated.

### Runtime dependencies

The following direct dependencies are pinned in `requirements.txt`:

| Package | Version |
|---|---|
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| Requests | 2.34.2 |
| scikit-learn | 1.9.1 |
| SciPy | 1.18.1 |
| urllib3 | 2.8.0 |
| FastAPI | 0.166.0 |
| Uvicorn (standard extras) | 0.56.0 |
| python-dotenv | 1.2.4 |
| cachetools | 8.0.5 |
| PyArrow | 26.0.1 |

Direct pins do not constitute a complete transitive dependency lock. Use the repository requirements rather than manually installing the latest packages. Streamlit is not needed for v2.

## 4. Configure the backend

Obtain your own API Read Access Token from [TMDB API settings](https://www.themoviedb.org/settings/api).

Copy the root environment template:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit the new root `.env`:

```dotenv
APP_ENV=development
TMDB_ACCESS_TOKEN=your_read_access_token
CORS_ORIGINS=
```

Replace the placeholder with your actual token. Use the read access token, not a frontend API key.

| Variable | Behaviour |
|---|---|
| `APP_ENV` | Defaults to `development`; accepts `development` or `production` |
| `TMDB_ACCESS_TOKEN` | Used only by the backend; mandatory in production |
| `CORS_ORIGINS` | Comma-separated allowed browser origins; mandatory in production |

With an empty CORS configuration in development, the backend permits:

- `http://localhost:5173`
- `http://127.0.0.1:5173`
- `http://localhost:4173`
- `http://127.0.0.1:4173`

Explicit origins replace these defaults. Wildcard origins are rejected. If Vite chooses a different port, either use the expected free port or configure that exact origin and restart the backend.

Development can start without a TMDB token, but live metadata requests will not succeed. Production rejects missing tokens or empty origin lists at configuration time.

Never commit `.env`, access tokens, deployment hooks or provider credentials. Do not put TMDB credentials in any `VITE_` variable: Vite configuration can be exposed in the browser bundle.

## 5. Check model artifacts

The runtime loads these repository artifacts:

```text
models/
├── movies.pkl
├── vectors.pkl
└── tfidf.pkl

data/
└── movie_metadata.json
```

`movies.pkl` and `vectors.pkl` are required at application startup. `movie_metadata.json` is loaded by the explanation service when needed. `tfidf.pkl` is the saved vectorizer for model development; normal runtime ranking does not load it.

The movie and vector row counts must match. The recorded v2 catalogue contains 4,803 movies. Normal installation does not require retraining. Only load trusted pickle files because unpickling can execute arbitrary code.

## 6. Start the backend

From the repository root with the Python environment active:

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Keep the terminal open.

| Resource | URL |
|---|---|
| API root | http://localhost:8000/ |
| Health | http://localhost:8000/api/health |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI | http://localhost:8000/openapi.json |

In another terminal:

```bash
curl http://localhost:8000/api/health
```

PowerShell alternative:

```powershell
Invoke-RestMethod http://localhost:8000/api/health
```

Illustrative response for the recorded catalogue:

```json
{
  "status": "healthy",
  "service": "Noir API",
  "movies_loaded": 4803,
  "commit": "local"
}
```

The commit defaults to `local` when `RENDER_GIT_COMMIT` is absent. Health confirms model readiness, not live TMDB connectivity.

## 7. Install and configure the frontend

Open a second terminal in the repository root:

```bash
cd frontend
npm ci
cp .env.example .env.local
```

PowerShell uses the same `cd` and `npm ci` commands; replace the copy command with:

```powershell
Copy-Item .env.example .env.local
```

Check `frontend/.env.local`:

```dotenv
VITE_API_URL=http://localhost:8000/api
```

The frontend has a localhost API fallback in development. An explicit API URL is mandatory for builds.

The uploaded manifest declares React and React DOM `^19.3.1`, Axios `^1.22.0`, Motion `^15.0.2`, Lucide React `^1.89.0`, Vite `^8.4.0` and ESLint `^10.15.0`. These are manifest ranges, not independently verified installed versions. `npm ci` uses the committed `package-lock.json` for reproducible dependency installation. Do not delete or regenerate the lockfile merely to bypass an installation error.

## 8. Start the frontend

From `frontend/`:

```bash
npm run dev
```

Open the URL printed by Vite, normally http://localhost:5173.

Keep both backend and frontend servers running. The browser communicates directly with FastAPI; the TMDB token stays on the backend.

### Smoke test

1. Confirm the homepage loads.
2. Search for Interstellar and select a suggestion.
3. Start discovery and check the hero banner and recommendation cards.
4. Change the recommendation count and toggle similarity scores and explanations.
5. Check the About page and return to discovery.
6. Check browser developer tools for network, CORS or console errors.
7. Confirm artwork and metadata load when TMDB is available.

Test the API independently if the UI fails:

```bash
curl 'http://localhost:8000/api/movies/search?q=Interstellar&limit=10'
curl 'http://localhost:8000/api/discover/157336?top_n=5&include_explanations=true'
```

On Windows, use `curl.exe` or `Invoke-RestMethod`. Discovery can return valid rankings with `null` external metadata; inspect the API reference for recovery behaviour.

## 9. Local production build and preview

Keep the backend running. Stop the frontend development server with Ctrl+C, then run from `frontend/`:

```bash
npm run lint
npm run build
npm run preview
```

Open http://localhost:4173 (or the URL printed by Vite). The development CORS defaults include this preview origin.

The build writes generated assets to `frontend/dist/`. Vite preview serves those assets for local verification; it is not the recommended production hosting server.

### API URL validation

The Vite configuration rejects a build without `VITE_API_URL`. When configured, the URL must:

- Be an absolute URL.
- Use HTTPS, except HTTP is permitted for `localhost`, `127.0.0.1` and `[::1]`.
- Point to the `/api` base path (trailing slashes are accepted).
- Contain no query string, fragment or embedded credentials.

For a local preview, use `http://localhost:8000/api`. For a cloud-targeted build, use `https://noir-api-i7sp.onrender.com/api` and ensure the preview origin is permitted by the deployed backend.

Vite embeds the API URL at build time. Rebuild after changing it. The preview configuration also applies security headers including Content Security Policy, whose connection allowlist is derived from the configured API origin. Actual Vercel response headers are configured separately.

To target the cloud API temporarily from macOS/Linux:

```bash
VITE_API_URL=https://noir-api-i7sp.onrender.com/api npm run build
VITE_API_URL=https://noir-api-i7sp.onrender.com/api npm run preview
```

PowerShell:

```powershell
$env:VITE_API_URL = "https://noir-api-i7sp.onrender.com/api"
npm run build
npm run preview
# After stopping preview:
Remove-Item Env:VITE_API_URL
```

Use the same API configuration for build and preview to avoid a CSP mismatch. The cloud service may cold-start after inactivity.

## 10. Development tools and tests

From the repository root in the Python environment:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
```

The development requirements include the runtime requirements plus Jupyter, ipykernel, matplotlib, seaborn, pytest, watchdog and httpx2. These extra dependencies are not version-pinned in the supplied file.

For verbose test output:

```bash
python -m pytest -v
```

For frontend validation, from `frontend/`:

```bash
npm ci
npm run lint
npm run build
npm audit --audit-level=high
```

Ensure `VITE_API_URL` is configured before building.

Optional Python dependency security scan, matching the CI approach:

```bash
python -m pip install pip-audit
python -m pip_audit
```

Audit results can change as vulnerability databases and resolved dependencies change. Investigate findings before changing dependency versions; do not blindly run forced dependency upgrades.

The recorded backend suite passed 80 tests before the revision-aware health change. Run the current suite to establish the result for your checkout.

### Notebook development (optional)

With development requirements installed, launch Jupyter from the repository root:

```bash
python -m jupyter lab
```

If the Lab command is unavailable, use `python -m jupyter notebook`. Open the notebooks in sequence and select the project's Python environment. See [Machine learning methodology](MACHINE_LEARNING.md) before regenerating artifacts.

## 11. Troubleshooting

| Symptom | Check or resolution |
|---|---|
| Python package installation fails | Verify Python 3.14.2, native architecture and pip; retain repository pins. |
| `ModuleNotFoundError` | Use the correct virtual environment and install requirements from the root. |
| Model startup error | Check trusted `movies.pkl` and `vectors.pkl`, dependency compatibility and matching row counts. |
| Missing explanations | Check `data/movie_metadata.json`. |
| API connection refused | Start Uvicorn on port 8000 and check the configured frontend URL. |
| Frontend build says API URL missing | Copy the frontend example to `.env.local`, or configure `VITE_API_URL` explicitly. |
| Invalid API URL error | Check scheme, `/api` path, and absence of credentials, query and fragment. |
| Browser CORS error | Check the actual frontend origin including port; restart backend after config changes. |
| Browser CSP connection error | Check preview API configuration matches the URL used in the build. |
| TMDB details missing / HTTP 503 | Verify backend token, network and upstream availability; wait for applicable cache expiry. |
| HTTP 429 | Respect `Retry-After`; avoid repeated requests during cooldown. |
| `npm ci` fails | Verify Node 26.x, compatible npm and synchronized package manifest/lockfile. |
| Port already occupied | Stop the conflicting process or choose another port and update API/CORS configuration. |
| Cloud API slow on first request | Render free hosting may cold-start; local Uvicorn does not have that hosting-specific delay. |

The frontend Axios timeout is 60 seconds. Slow or failed metadata requests may still yield partially enriched recommendations.

## 12. Stop and restart

Press Ctrl+C in each running server terminal. To leave an activated Python environment, run `deactivate`.

For subsequent sessions:

```bash
# Terminal 1 — repository root
source .venv/bin/activate
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2 — repository root
cd frontend
npm run dev
```

Windows users can use the explicit virtual environment Python executable described above.

Reinstall dependencies when repository dependency manifests change. Restart servers after changing environment files; rebuild the frontend for production-mode changes.

## 13. Working on Noir

Create a feature branch for changes rather than pushing directly to `development/v2`. Open a pull request targeting `development/v2` and review backend and frontend CI results before merging. Deployment jobs are intended to run after qualifying pushes to that branch, not on pull requests.

Branch protection enforcement depends on GitHub repository plan and settings; verify enforcement separately.

Do not commit local environments, `node_modules`, generated builds, `.vercel` configuration or credentials. Keep `.env.example` files as safe templates.

## 14. Original Streamlit version

For Noir v1, clone the `v1.0.0` tag into a separate directory and follow its [original README](https://github.com/CodeFoodiee/Noir/tree/v1.0.0). Do not apply the v2 dependencies or server commands to v1.

---

*Every great film leads to another.*
