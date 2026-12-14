# Continuous integration and deployment

[README](../README.md) · [Deployment](DEPLOYMENT.md) · [Architecture](ARCHITECTURE.md) · [Installation](INSTALLATION.md)

Workflow: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). Workflow name: **Noir CI**.

## 1. Triggers and permissions

The workflow runs on pushes to `development/v2` and pull requests targeting `development/v2`. Deployment jobs additionally require a push event on `refs/heads/development/v2`. Pull requests validate only; `main` and release tags are not configured triggers.

GitHub token permissions are `contents: read`. Concurrency group is `noir-ci-${{ github.ref }}` with `cancel-in-progress: true`. New runs for the same ref can cancel earlier runs, but cancellation cannot guarantee stopping a deployment already accepted by an external provider.

```mermaid
flowchart TD
    A[Push or pull request to development/v2] --> B[Backend Validation]
    A --> C[Frontend Validation]
    B --> D{Both pass and push to v2?}
    C --> D
    D -->|No| E[No deployment]
    D -->|Yes| F[Trigger Render deployment]
    F --> G{Health and SHA verified?}
    G -->|No| H[Fail; skip frontend]
    G -->|Yes| I[Pull Vercel production configuration]
    I --> J[Build production artifacts]
    J --> K[Deploy prebuilt frontend]
```

## 2. Jobs

| Job ID | Display name | Runner | Timeout |
|---|---|---|---|
| `backend` | Backend Validation | ubuntu-24.04 | 15 min |
| `frontend` | Frontend Validation | ubuntu-latest | 10 min |
| `deploy-backend` | Deploy Backend to Render | ubuntu-24.04 | 15 min |
| `deploy-frontend` | Deploy Frontend to Vercel | ubuntu-24.04 | 10 min |

Backend and frontend validation run independently. Backend deployment needs both validation jobs; frontend deployment needs both validations and backend deployment.

### Backend validation

1. Checkout (`actions/checkout@v6`).
2. Set up Python (`actions/setup-python@v6`) using `.python-version`; cache pip using both requirements files.
3. Upgrade pip, install `requirements-dev.txt`.
4. Run `python -m pip check`.
5. Run `python -m pytest -q`.
6. Install `pip-audit` and run `python -m pip_audit`.

`APP_ENV=development` is set. The workflow does not inject the production TMDB token for tests. Tests should mock external services where appropriate. Python 3.14.2 is pinned; Ubuntu 24.04 was selected after an earlier runner compatibility failure.

### Frontend validation

Working directory: `frontend/`. The job sets `VITE_API_URL=https://noir-api-i7sp.onrender.com/api`.

1. Checkout (`actions/checkout@v6`).
2. Set up Node 26.x (`actions/setup-node@v7`), caching npm using `frontend/package-lock.json`.
3. `npm ci`
4. `npm run lint`
5. `npm run build`
6. `npm audit --audit-level=high`

The npm audit threshold fails on high or critical vulnerabilities, not every lower-severity advisory. Python audit and npm audit check known dependency advisories, not the absence of all security defects. No automated browser test or frontend unit-test command is configured here.

### Backend deployment

The job requires both validation jobs to succeed. It checks the deploy hook secret is nonempty and sends a POST with curl (60-second maximum), appending the workflow Git SHA as `ref` to the existing hook URL. Successful HTTP delivery is only a trigger acknowledgement.

A second step polls `https://noir-api-i7sp.onrender.com/api/health`:

- Up to 40 attempts.
- Connection timeout: 5 seconds; total curl timeout: 10 seconds.
- Requests include `Cache-Control: no-cache`.
- Wait 10 seconds after unsuccessful attempts.
- `jq -e` requires `.status == "healthy"`, `.commit == github.sha` and `.movies_loaded > 0`.
- Successful verification logs `Backend deployment verified successfully.` and exits zero.
- Exhaustion logs `Backend deployment verification timed out.` and exits one.

The job timeout is 15 minutes, so platform scheduling and hook latency can affect the effective polling budget. The check does not verify TMDB connectivity or require the exact catalogue count. It is not a frontend smoke test.

### Frontend deployment

Requires successful backend deployment and both validation jobs, and runs from `frontend/`.

```bash
npm install --global vercel@69.1.0
vercel pull --yes --environment=production --token="$VERCEL_TOKEN"
vercel build --prod --token="$VERCEL_TOKEN"
vercel deploy --prebuilt --prod --token="$VERCEL_TOKEN"
```

The job checks out the workflow revision and sets up Node 26.x with npm caching. Vercel production configuration is retrieved during this job. The earlier validation build is not uploaded as an artifact: the deployment build is separate. The workflow does not independently check the live frontend after deployment.

## 3. Secrets

Manage repository Actions secrets under Settings > Secrets and variables > Actions.

| Name | Purpose |
|---|---|
| `RENDER_DEPLOY_HOOK` | Existing authenticated Render deploy hook |
| `VERCEL_ORG_ID` | Vercel organization/team identifier |
| `VERCEL_PROJECT_ID` | Vercel project identifier |
| `VERCEL_TOKEN` | Scoped Vercel deployment token |

The Render TMDB token belongs in Render environment configuration; Vercel API base URL is public build configuration. Do not copy token values into the repository, command examples, logs or documentation. Rotate tokens before expiry or immediately after suspected disclosure. Check that the exact secret name is `VERCEL_TOKEN`, not `VARCEL_TOKEN`.

Keep `.env`, `.env.local`, `.vercel/` and other credential-bearing files out of Git. Review staged files before every commit.

## 4. Branch workflow

The intended ruleset is `Noir v2 Protection`, active and targeting only `development/v2`, with no bypass list, deletion and force-push restrictions, pull request requirement, zero required approvals for solo development, required up-to-date branch, and two required checks:

- Backend Validation (GitHub Actions)
- Frontend Validation (GitHub Actions)

The ruleset was configured by the maintainer; actual enforcement on the private repository has not been independently verified. Follow the PR convention even if the account plan does not enforce it. Do not require deploy jobs on PRs, since they are intentionally skipped.

```bash
git switch development/v2
git pull --ff-only origin development/v2
git switch -c feature/example
# Make and test changes.
git add path/to/changed-file
git diff --cached --check
git commit -m "feat: describe change"
git push -u origin feature/example
```

Open a PR targeting `development/v2`, not `main`. Wait for both validation checks. Review and merge through GitHub. The resulting push triggers the production deployment workflow. After merge, update the local branch with `git pull --ff-only`.

## 5. Local validation before PR

From repository root using the intended virtual environment:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
python -m pip install pip-audit
python -m pip_audit
```

From `frontend/`, configure `VITE_API_URL` (see installation guide), then:

```bash
npm ci
npm run lint
npm run build
npm audit --audit-level=high
```

Never resolve audit findings by blindly forcing dependency upgrades. Review compatibility, update lockfiles deliberately and rerun tests.

## 6. Failure behavior and verification

| Failure | Effect |
|---|---|
| Backend or frontend validation fails | Both deployment jobs skip |
| Render hook fails | Frontend deployment skips |
| Health or revision verification times out | Frontend deployment skips; Render may already have deployed |
| Vercel pull/build/deploy fails | Backend may remain on the new revision |
| PR validation passes | Deployment still skips by event condition |
| Workflow canceled | External deployment may continue |

Inspect job logs and provider deployment history. Do not rerun a stale workflow revision without checking the current branch and deployed pair. Prefer fixing the issue and using a new validated commit; see [deployment recovery](DEPLOYMENT.md#6-recovery-and-rollback).

Recorded development evidence includes successful Render and Vercel deployment jobs and a previously recorded 80 passing backend tests. The intentional failing-run experiment was performed, but independent evidence of skipped provider deployments and the latest revision-aware gate success remains outstanding. The uploaded workflow confirms the gate is implemented, not that it has passed in production.

### Release verification checklist

- [ ] PR validation passes, deployment jobs skipped.
- [ ] A validated v2 push runs both deployment jobs in order.
- [ ] Render health reports the exact workflow SHA.
- [ ] Vercel production alias serves the intended revision.
- [ ] Intentional failed validation does not trigger either provider.
- [ ] Ruleset enforcement confirmed or explicitly recorded as deferred.
- [ ] Production smoke tests and release checks recorded.

## 7. Known limitations and future hardening

- No automatic rollback, atomic cross-provider release or post-deploy frontend smoke test.
- Same-ref cancellation can race with already-triggered external deployments; consider serialized release orchestration.
- Workflow has no path filters, so documentation-only merges also trigger deployment.
- Action references are major-version tags, not immutable commit SHAs; Python audit installation is unpinned.
- No dedicated deployment environment approval or separate staging pipeline is configured.
- Python direct runtime dependencies are pinned, but development and transitive packages are not fully locked.
- No automated token expiry monitoring is configured.

These are possible improvements, not claims of existing functionality. No workflow or infrastructure settings were changed to create this document.
