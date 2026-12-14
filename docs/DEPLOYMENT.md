# Production deployment

[README](../README.md) · [Installation](INSTALLATION.md) · [Architecture](ARCHITECTURE.md) · [CI/CD](CI_CD.md) · [API](API.md)

Noir v2 uses a React/Vite frontend on Vercel and a FastAPI backend on Render. This guide records the project configuration, not a guarantee of provider availability or free-tier quotas. The original `main` branch and `v1.0.0` tag are not deployment targets.

## Production endpoints

| Service | URL |
|---|---|
| Frontend | https://noir-psi-five.vercel.app |
| Backend | https://noir-api-i7sp.onrender.com |
| API base | https://noir-api-i7sp.onrender.com/api |
| Health | https://noir-api-i7sp.onrender.com/api/health |
| Swagger | https://noir-api-i7sp.onrender.com/docs |
| OpenAPI | https://noir-api-i7sp.onrender.com/openapi.json |

```mermaid
flowchart LR
    U[Browser] --> V[Vercel static frontend]
    V -->|HTTPS JSON| R[Render FastAPI]
    R --> M[Local model artifacts]
    R --> T[TMDB API]
    U -->|Artwork| I[TMDB image CDN]
```

## 1. Render backend

Use the existing `noir-api` web service, connected to the private repository with access to `development/v2`. The deployed configuration is a Python service with repository root as its working directory, one Uvicorn worker and a free-tier instance (recorded allocation: 512 MB RAM, 0.15 CPU). Confirm the current dashboard settings before changing anything.

| Setting | Value |
|---|---|
| Branch | `development/v2` |
| Root directory | Repository root |
| Runtime | Python |
| Build command | `python -m pip install -r requirements.txt` |
| Health check path | `/api/health` |
| Auto deploy | Off; GitHub Actions owns deployment triggers |

The build command above is the recommended equivalent of installing the runtime requirements; confirm the existing dashboard command before replacing it.

Start command:

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port $PORT --workers 1 --log-level info --proxy-headers --forwarded-allow-ips="127.0.0.1"
```

Do not use `--reload` in production. Do not add workers without measuring memory and revisiting process-local caches and request limits. Do not broaden forwarded-header trust to arbitrary clients.

### Backend environment

Set variables in the Render service environment, not a committed `.env` file.

| Name | Value / purpose |
|---|---|
| `APP_ENV` | `production` |
| `PYTHON_VERSION` | `3.14.2` |
| `TMDB_ACCESS_TOKEN` | Private TMDB API Read Access Token |
| `CORS_ORIGINS` | `https://noir-psi-five.vercel.app,http://localhost:4173` |
| `PORT` | Platform-provided listening port |
| `RENDER_GIT_COMMIT` | Platform-provided deployed Git revision; do not manually override |

The recorded CORS configuration includes a local preview origin for development verification. Remove it when no longer needed. Never use wildcard origins. Production startup requires a token and configured origins; this does not verify that TMDB credentials work. Keep the API token exclusively on the backend.

The model artifacts `models/movies.pkl` and `models/vectors.pkl` must be available at startup; `data/movie_metadata.json` supports explanations. Only use trusted pickle artifacts.

### Deploy hook

Keep the existing Render deploy hook in GitHub Actions secret `RENDER_DEPLOY_HOOK`. The workflow appends `&ref=${COMMIT_SHA}` to the existing hook URL (which already has a query parameter). Never paste the hook into logs, issues or documentation. Disable independent automatic deployment triggers to avoid bypassing validation.

## 2. Vercel frontend

The existing Vercel project is `codefoodiee/noir` on the Hobby plan. Its CLI workflow runs from `frontend/`, with project root `./` relative to that working directory. Preserve this arrangement unless intentionally migrating the project.

| Setting | Value |
|---|---|
| Framework | Vite |
| Node.js | 26.x |
| Install | `npm ci` (validation job) |
| Build | `npm run build` / Vercel Vite build |
| Output | `dist` |
| Git integration | Disconnected in the recorded setup; CI deploys through CLI |
| Production variable | `VITE_API_URL=https://noir-api-i7sp.onrender.com/api` |

Configure `VITE_API_URL` in the Vercel production environment. It is a public build-time value, not a secret. Changing it requires a rebuild. The Vite configuration rejects missing build URLs, non-local HTTP, URLs without the `/api` base path, query strings, fragments and embedded credentials.

The CI pipeline uses Vercel CLI `69.1.0`, pulls production configuration, builds production artifacts, then deploys those artifacts with `--prebuilt --prod`. Do not use a routine local `vercel --prod` deployment; it bypasses CI validation.

If changing the backend hostname, update the Vercel environment, `frontend/vercel.json` CSP, CI validation URL and health URL. If changing the frontend hostname, update backend CORS and frontend canonical URL, Open Graph metadata, structured data and sitemap.

## 3. HTTP security configuration

Frontend `frontend/vercel.json` applies seven headers to all matching paths:

| Header | Value / intent |
|---|---|
| Content-Security-Policy | Self-hosted scripts and fonts; inline styles; TMDB artwork; configured Render API; no objects or frames |
| X-Content-Type-Options | `nosniff` |
| X-Frame-Options | `DENY` |
| Referrer-Policy | `strict-origin-when-cross-origin` |
| Permissions-Policy | `camera=(), microphone=(), geolocation=()` |
| Cross-Origin-Opener-Policy | `same-origin` |
| Strict-Transport-Security | `max-age=31536000` |

The frontend policy allows `data:` images and fonts, inline styles, and HTTPS images from `image.tmdb.org`. It sets `base-uri` and `form-action` to self. Backend middleware adds nosniff, frame denial, referrer and permissions policies; the generic 500 handler also adds no-store and conditional CORS. These controls reduce exposure but are not authentication or a comprehensive security audit.

CORS allows configured browser origins, GET and Content-Type, without credentials; Retry-After and the two rate-limit headers are exposed. Non-browser clients are not restricted by CORS.

## 4. Deployment verification

After the CI workflow completes, inspect both provider deployment dashboards and GitHub Actions logs.

```bash
curl --fail --silent --show-error https://noir-api-i7sp.onrender.com/api/health
curl -I https://noir-psi-five.vercel.app
curl --fail --silent --show-error 'https://noir-api-i7sp.onrender.com/api/discover/157336?top_n=5'
```

Expected health structure (illustrative revision):

```json
{
  "status": "healthy",
  "service": "Noir API",
  "movies_loaded": 4803,
  "commit": "<deployed-git-sha>"
}
```

Check that the SHA is the intended deployed revision. A local service uses `local` when the Render variable is absent. Readiness confirms model loading, not live TMDB availability.

Smoke test instant discovery from suggestions, selected movie artwork, recommendations, explanations, 40-film discovery, missing metadata recovery, browser history and deep links, desktop search docking, mobile docking below the fixed header, unified mobile transitions, preferences expansion and browser console errors. Verify the frontend production alias points to the intended deployment. Record desktop/mobile Lighthouse and structured-data validation separately.

### v2.0.0 release-candidate evidence

| Check | Recorded result |
|---|---|
| Backend local regression | 80 passed |
| URL navigation regression | 12/12 reported passed |
| Latest UI merge workflow | All four validation and deployment jobs reported passed |
| Latest production UI regression | 10/10 confirmed by maintainer |
| Earlier production homepage Lighthouse (2026-12-14) | 100 in all four categories, desktop and mobile |
| Repeat Lighthouse after UI deployment | Reported complete; numerical results not supplied |
| Schema.org WebApplication (2026-12-14) | 0 errors, 0 warnings |

Earlier Lighthouse measurements are laboratory scores, not final-build scores or real-user performance guarantees. The documentation-only release merge triggers another deployment: verify its SHA and all four jobs before creating the tag.

## 5. Logs and operational limits

- GitHub Actions: validation, deploy hook, readiness attempts and Vercel CLI output.
- Render: model loading, Uvicorn logs, upstream failures and cooldown warnings.
- Vercel: build and deployment logs; inspect browser network errors separately.
- Do not log secrets or share screenshots containing token values.

The free backend can sleep after inactivity; first requests can be slow. Recorded warm discovery requests averaged about 145 ms, with a post-idle observation of about 36 seconds. These are historical observations, not a service-level objective. The frontend timeout is 60 seconds. Production memory/CPU measurements were not independently available in the recorded setup.

Caches, concurrency limits and rate limits are process-local and reset on restart. Proxy addressing has previously appeared shared, so per-public-client rate limiting is not verified. Do not treat the health endpoint as proof of upstream availability.

## 6. Recovery and rollback

Deployments are sequential, not atomic. A backend can become live while the frontend deployment fails. No automatic rollback is configured.

1. Identify the last known compatible frontend and backend revisions from GitHub Actions and provider deployment history.
2. Inspect the failure before rerunning: reruns target the original workflow revision, not necessarily the current branch tip.
3. Prefer a corrective or revert commit via pull request into `development/v2`, so normal validation and deployment run. Avoid force pushes.
4. If urgent provider-side recovery is necessary, use the existing provider dashboard rollback/redeploy controls if available to the account, select a compatible known-good pair, and verify health SHA, frontend alias and discovery. Provider-side recovery bypasses normal CI; record it and reconcile Git afterward.
5. Do not roll back to `v1.0.0` using this infrastructure: it is a different application architecture.

## 7. Troubleshooting

| Symptom | Check |
|---|---|
| Render build fails | Python version, runtime requirements, model artifacts, build logs |
| Startup fails | APP_ENV, CORS_ORIGINS, TMDB token presence |
| Health returns old SHA | Render deployment status, hook ref, RENDER_GIT_COMMIT |
| Frontend build rejects API URL | Production environment and `/api` suffix |
| Browser blocks API | CORS origin, CSP connect-src, HTTPS |
| Missing metadata | TMDB token validity, upstream errors, cache and cooldown |
| 429 | Retry-After; wait, avoid repeated requests |
| Vercel pull fails | Token validity, team scope, project and org IDs |
| Slow first response | Render cold start; check logs before retrying |

## 8. Secret hygiene and release checks

Root and frontend ignore rules exclude actual environment files, local environments and generated dependencies/builds. Frontend also ignores `.vercel/`. Example environment templates are intentionally retained. Ignore rules do not remove already tracked files: inspect `git status` and staged changes, and rotate any exposed secret.

Before tagging, confirm the final release-documentation merge workflow and exact health SHA, the frontend alias, documentation links and absence of secrets. Preserve the earlier audit evidence and record the repeat Lighthouse numerical results when available. The intentional-failure deployment job details and direct-push rejection remain unverified. No new live deployment was performed while writing this guide.
