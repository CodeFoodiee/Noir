# Security Policy

## Supported versions

| Version | Maintenance status |
| --- | --- |
| v2.0.0 | Current v2 edition; maintained by the project maintainer |
| `development/v2` | Active development and deployment branch |
| v1.0.0 | Preserved legacy Streamlit release; no ongoing security maintenance promised |

This policy describes the v2 implementation. Versioned v2.0.0 availability begins when its Git tag is published. No fixed support period is promised.

## Reporting a vulnerability

Report suspected vulnerabilities privately to the repository maintainer (Deepesh, GitHub: [CodeFoodiee](https://github.com/CodeFoodiee)) through an existing private contact channel. If GitHub private vulnerability reporting is enabled for the repository, that channel may also be used. Do not publish exploit details, tokens or personal information in public issues, pull requests or comments.

Include the affected version or commit, component, expected and observed behaviour, minimal safe reproduction steps, potential impact and any suggested mitigation. Redact credentials and sensitive logs. Do not test against production without explicit authorization, disrupt service, access other users' data or exceed rate limits. Coordinate disclosure with the maintainer before publishing details. No response-time or bounty commitment is made.

## Security model

Noir v2 is a public, read-only movie discovery application. It has no user authentication, account storage or authorization layer. CORS is a browser-origin restriction, not authentication; direct HTTP clients can access the public API. The frontend receives public API URLs and movie metadata, never the TMDB bearer token.

```mermaid
flowchart LR
    U[Browser] -->|HTTPS| F[Vercel frontend]
    U -->|HTTPS / JSON| B[Render FastAPI]
    B -->|Server-side bearer token| T[TMDB API]
    B --> M[Trusted local model artifacts]
    G[GitHub Actions] -->|Deployment credentials| B
    G -->|Deployment credentials| F
```

## Implemented controls

### Backend

- Explicit integer movie ID bounds (1–2147483647), search length (1–200 characters), search result limit (1–50) and recommendation count (1–40).
- Search strips whitespace, rejects blank queries and treats search text literally rather than as a regular expression.
- Production requires a nonempty TMDB token and configured CORS origins. Wildcard origins are rejected. CORS permits GET, the Content-Type request header and no credentials; rate-limit response headers are exposed.
- Debug mode is disabled. Unexpected exceptions return a generic HTTP 500 response with `Cache-Control: no-store`, rather than exposing exception details to clients. The error handler applies security headers and permits CORS only for configured origins.
- Security middleware sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin` and `Permissions-Policy: camera=(), microphone=(), geolocation=()`.
- The public health endpoint reports service status, loaded movie count and deployment commit. The commit is intentionally public operational metadata, not a secret. Health does not verify live TMDB availability.

### Rate limiting and upstream protection

The backend uses a process-local sliding 60-second window, keyed by the observed client host and endpoint category. A lock protects the history cache, which is bounded to 10,000 keys.

| Endpoint category | Requests per minute |
| --- | ---: |
| Search | 120 |
| Movie details | 60 |
| Recommendations | 60 |
| Explanations | 60 |
| Discovery | 20 |
| Catalogue | 10 |
| Other `/api/` routes | 60 |
| Health | Exempt |

OPTIONS requests bypass the limiter. Exceeded limits return HTTP 429 with `Retry-After`, `X-RateLimit-Limit` and `X-RateLimit-Remaining`. Accepted limited requests receive the limit and remaining headers. These are not guaranteed per-user quotas: Render proxy observations indicate potentially shared client identities, and counters reset on process restart or cache eviction.

TMDB protection includes bounded concurrent requests (8 per process), a 5-second semaphore acquisition timeout, single-flight request deduplication, a 15-second shared-result wait, HTTP connect/read timeouts (5/10 seconds), retry handling for transient server failures and a cooldown on upstream 429 responses. These mechanisms reduce upstream pressure but do not guarantee a fixed total request duration or protection against distributed denial of service.

### Frontend

Production headers are defined in `frontend/vercel.json`:

| Header | Policy |
| --- | --- |
| Content-Security-Policy | Self-hosted scripts; styles allow inline declarations; images allow self, data and TMDB image host; connections allow self and the configured production API origin; objects and framing disallowed |
| X-Content-Type-Options | `nosniff` |
| X-Frame-Options | `DENY` |
| Referrer-Policy | `strict-origin-when-cross-origin` |
| Permissions-Policy | Camera, microphone and geolocation disabled |
| Cross-Origin-Opener-Policy | `same-origin` |
| Strict-Transport-Security | `max-age=31536000` |

The CSP also restricts base URIs and form actions to self. Inline styles are permitted for UI compatibility; this is a deliberate trade-off, not a claim of a strict nonce-based CSP. Vite preview has its own security header configuration. Production API URLs must use HTTPS for non-local hosts and point to `/api` without embedded credentials, query strings or fragments.

## Secrets and credentials

| Secret/configuration | Storage |
| --- | --- |
| `TMDB_ACCESS_TOKEN` | Root local `.env` or Render environment |
| `RENDER_DEPLOY_HOOK` | GitHub Actions secret |
| `VERCEL_TOKEN` | GitHub Actions secret |
| `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` | GitHub Actions secrets |
| `VITE_API_URL` | Public frontend build configuration; not a secret |

Never commit actual `.env` files, `.env.local`, Vercel-generated credentials, deploy hook URLs or access tokens. Commit only sanitized environment templates. Vite-prefixed variables are exposed to the browser bundle; never place private credentials in them. Keep deployment credentials scoped as narrowly as the provider supports. Rotate them before expiry and immediately revoke and replace any exposed token or hook; deleting a file in a later commit does not remove earlier Git history. Review logs and deployments following an exposure.

## Dependencies and model artifacts

CI runs `pip check`, backend tests, `pip-audit`, `npm ci`, ESLint, a production frontend build and `npm audit --audit-level=high`. The npm threshold gates high and critical findings; lower severity findings may remain. Direct Python runtime dependencies are pinned, but development and transitive dependencies are not fully locked. GitHub Actions references use major-version tags; full commit-SHA pinning is a future hardening option. Audits detect known reported vulnerabilities, not all security defects.

The recommendation engine deserializes trusted repository artifacts (`movies.pkl`, `vectors.pkl`) using pickle. Never load arbitrary user-supplied pickle files; deserialization can execute code. Treat changes to model artifacts and dependency manifests as security-sensitive and review their provenance.

## Deployment safeguards

- Workflow permissions are limited to `contents: read` for the GitHub token.
- Backend and frontend validation must succeed before a push to `development/v2` triggers Render deployment.
- The readiness gate checks the exact expected Git commit, healthy status and a positive loaded movie count before permitting Vercel deployment.
- Pull requests run validation without deployment jobs. An active branch ruleset was observed with both validation checks required on pull requests; actual rejection of a direct push has not been tested. Use reviewed pull requests regardless of enforcement availability.
- Deployments are not atomic across providers. Automatic rollback is not implemented. Cancelled workflow runs may leave a provider-side deployment in progress.

## Verification and scope

The controls above are implementation descriptions, not a certification, independent penetration test or guarantee of security. Previously recorded tests and deployment checks provide regression evidence only. The maintainer reported the latest UI merge and deployment successful; verify the release-documentation revision and production responses before tagging. For operational constraints see [Known limitations](docs/LIMITATIONS.md), [Deployment](docs/DEPLOYMENT.md) and [CI/CD](docs/CI_CD.md).
