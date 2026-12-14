# Contributing to Noir

Thank you for your interest in Noir — Cinema beyond the ordinary.

These guidelines describe the development workflow for Noir v2. Contributions are subject to repository access and maintainer approval. The repository is currently private; access must be arranged with the maintainer.

## 1. Before contributing

- Read the [README](README.md) and [architecture guide](docs/ARCHITECTURE.md).
- Follow the [installation guide](docs/INSTALLATION.md) to set up the application.
- Discuss significant architectural changes, dependencies or model changes with the maintainer before implementation.
- Report security vulnerabilities privately as described in [SECURITY.md](SECURITY.md), not in public issues or pull requests.

## 2. Branch strategy

| Branch or reference | Purpose |
| --- | --- |
| `main` | Original stable v1 application during v2 development |
| `v1.0.0` | Preserved Streamlit release tag |
| `development/v2` | v2 integration and deployment branch |
| `feature/*` | New features and improvements |
| `fix/*` | Bug fixes |
| `docs/*` | Documentation-only changes |
| `refactor/*` | Internal restructuring |

Do not push directly to `development/v2`, force-push shared branches, or alter historical release tags. Use pull requests even if branch ruleset enforcement is unavailable on the current GitHub plan. Keep v1 changes separate from v2 unless the maintainer explicitly authorizes them.

## 3. Development workflow

From the repository root, with a clean working tree:

```bash
git switch development/v2
git pull --ff-only origin development/v2
git switch -c feature/movie-discovery-improvement
```

Implement a focused change, update tests and documentation, then run the checks below. Review your changes before committing:

```bash
git status --short
git diff
```

Stage only relevant files, review the staged diff, and commit:

```bash
git add path/to/changed-file
git diff --cached --check
git diff --cached
git commit -m "feat: improve movie discovery"
git push -u origin feature/movie-discovery-improvement
```

Open a pull request with `development/v2` as the base branch. Resolve conflicts, ensure validation passes, and obtain maintainer approval where applicable. A solo maintainer can review their own changes; the configured ruleset requires zero formal approvals, not zero review effort.

## 4. Commit messages

Use Conventional Commits-style messages with concise, imperative descriptions:

| Prefix | Example |
| --- | --- |
| `feat` | `feat: add discovery preferences` |
| `fix` | `fix: handle unavailable movie metadata` |
| `docs` | `docs: update API reference` |
| `refactor` | `refactor: simplify metadata retrieval` |
| `test` | `test: cover invalid movie identifiers` |
| `perf` | `perf: reduce repeated similarity calculations` |
| `ci` | `ci: verify deployed backend revision` |
| `build` | `build: update frontend dependencies` |
| `chore` | `chore: update repository configuration` |

Optional scopes such as `fix(api): handle missing metadata` are welcome. Identify breaking changes explicitly and document migration requirements. These are contributor conventions, not a claim that commit-message linting is enforced.

## 5. Coding standards

### Backend and machine learning

- Use Python 3.14.2, as recorded in `.python-version`.
- Prefer clear names, four-space indentation, focused functions and type hints where useful.
- Keep route orchestration in `backend/main.py`, reusable services in `backend/services/`, middleware in `backend/middleware/`, and recommendation logic in `src/`.
- Validate input, preserve HTTP error semantics and avoid exposing internal exceptions or tokens.
- Keep network calls bounded and preserve cache synchronization and concurrency limits.
- Avoid loading models repeatedly or creating a full pairwise similarity matrix in the runtime request path.
- Treat serialized pickle artifacts as trusted inputs only. Never introduce untrusted pickle files.
- Document preprocessing or ranking changes, including reproducibility steps and effects on recommendation quality.

### Frontend

- Use Node.js 26.x and install dependencies using `npm ci`.
- Prefer functional React components and reusable hooks.
- Follow the existing ESLint configuration and component organization.
- Keep API communication centralized in `frontend/src/services/api.js`.
- Preserve loading, error, offline, retry and missing-metadata states.
- Maintain Noir's black-and-gold visual identity, responsive layout, keyboard navigation, accessible labels and reduced-motion behavior.
- Cancel obsolete requests where appropriate and avoid introducing stale state updates.
- Do not put credentials in `VITE_*` variables; they are exposed in client builds.

## 6. Validation before opening a pull request

### Backend

Activate the Python virtual environment described in the installation guide, then run from the repository root:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
python -m pip install pip-audit
python -m pip_audit
```

Add regression tests for changed behavior. Mock external TMDB calls in automated tests rather than requiring live credentials. Do not weaken existing assertions merely to make a failing test pass.

### Frontend

From `frontend/`, configure `VITE_API_URL` in `.env.local` for the intended backend, for example `http://localhost:8000/api` for local testing. Then run:

```bash
npm ci
npm run lint
npm run build
npm audit --audit-level=high
```

For manual validation, use `npm run dev` or `npm run preview` after building. Check search, movie discovery, recommendation count changes, missing metadata, error recovery, navigation, responsive layouts and keyboard interaction as relevant to the change. Keep both local servers running when using the local API.

Do not run automatic dependency fixes blindly; inspect version changes, lockfiles and regression results.

## 7. Pull request checklist

- [ ] The PR targets `development/v2`, not `main`.
- [ ] Changes are focused and described clearly.
- [ ] Backend tests and dependency consistency checks pass.
- [ ] Frontend lint and production build pass.
- [ ] Dependency audit findings are resolved or discussed with the maintainer.
- [ ] Regression tests and manual checks cover affected behavior.
- [ ] API, architecture or installation documentation is updated where relevant.
- [ ] No secrets, generated builds, virtual environments or unrelated files are committed.
- [ ] UI changes include screenshots or reproduction steps where helpful.
- [ ] Required GitHub Actions validation jobs pass before merging.

Include a summary, motivation, validation evidence, known limitations and any deployment or migration considerations in the PR description.

## 8. CI/CD and deployment

The `Noir CI` workflow validates pushes and pull requests targeting `development/v2`. The two validation jobs are `Backend Validation` and `Frontend Validation`.

A successful push to `development/v2` can trigger a Render deployment, followed by revision-aware backend health verification and then Vercel deployment. Pull requests do not run the production deployment jobs. Documentation-only merges currently also trigger this workflow.

Do not manually deploy as part of an ordinary feature branch or PR. After merging, verify GitHub Actions, the Render health endpoint and the live frontend. Escalate failed deployments to the maintainer; deployment is not atomic and rollback is manual.

See [CI/CD](docs/CI_CD.md) and [Deployment](docs/DEPLOYMENT.md) for details. Branch ruleset enforcement and the latest readiness-gate execution should be verified before release.

## 9. Reporting bugs and proposing features

Use repository issues if available to you, or communicate privately with the maintainer. A bug report should include the affected version or commit, environment, reproduction steps, expected and actual behavior, and sanitized logs or screenshots. Feature proposals should explain the problem, intended behavior and relevant trade-offs.

Never include API tokens, deployment hooks, cookies, private user data or unredacted environment files. Security-sensitive reports belong in the private disclosure process.

## 10. Documentation and data

Keep Markdown links relative where practical. Label illustrative examples and distinguish measured results from assumptions. Do not claim unmeasured accuracy, security certification or cross-platform verification. Update the changelog for notable user-facing changes when appropriate.

Respect dataset and third-party service terms, including TMDB attribution. Do not assume that private repository access grants permission to redistribute code, data or artwork; follow applicable licensing and maintainer guidance.

---

Every great film leads to another.
