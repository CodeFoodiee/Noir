# Changelog

All notable changes to Noir are documented in this file. The format is inspired by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and version identifiers follow the project's semantic versioning convention.

## [Unreleased]

No changes recorded beyond v2.0.0.

## [2.0.0] — 2026-12-14 (planned publication date)

Noir v2 replaces the original Streamlit application with a decoupled React frontend and FastAPI backend. The application is deployed to Render and Vercel. This entry describes the v2.0.0 release candidate; the formal release is published only after the final documentation merge and deployment checks.

### Added

- FastAPI REST API with movie catalogue, title search, movie details, ranked recommendations, explanations, discovery and health endpoints.
- React/Vite cinematic discovery interface with a persistent search bar, hero banners, movie cards, recommendation preferences and an About page.
- Adjustable recommendation counts up to 40, optional similarity scores and metadata-based explanations.
- TMDB attribution and live movie artwork and metadata integration.
- Responsive layouts, keyboard navigation, reduced-motion support and accessible loading/error states.
- Metadata recovery, retry controls, rate-limit countdowns and network-status feedback.
- Search metadata, social sharing banner, robots.txt, sitemap and structured data.
- GitHub Actions backend and frontend validation, dependency vulnerability scans and automated Render and Vercel deployment jobs.
- Revision-aware backend health endpoint and readiness gate requiring the expected Git commit and a nonempty loaded catalogue before frontend deployment.
- Developer documentation for architecture, machine learning, API usage, installation, deployment, CI/CD, security, limitations and contributions.
- Client-side routing with shareable movie discovery URLs.
- Browser history navigation and direct URL restoration.
- Instant movie discovery from clicked, tapped or keyboard-selected search suggestions.
- Separate mobile search docking destination below the fixed navigation header.

### Changed

- Separated presentation, API, recommendation logic and external metadata fetching into distinct layers.
- Optimized recommendation ranking using on-demand cosine similarity and bounded ranking caches rather than relying on a full pairwise similarity matrix at runtime.
- Improved backend latency and frontend rendering through concurrent metadata retrieval, caching and progressive loading.
- Increased the maximum recommendation count to 40.
- Configured Python 3.14.2, Node.js 26.x and production environment validation.
- Configured production application logging and frontend/backend hosting settings.
- Disabled Vite DevTools in the v2 build configuration.
- Expanded the search input to the available width after removing the separate submit button.
- Unified mobile discovery screen transitions while preserving desktop animations and the animated mobile preferences dropdown.

### Fixed

- Improved mobile responsiveness, search keyboard navigation and UI stability.
- Removed redundant search input focus outline.
- Improved handling of unavailable movie metadata and upstream service failures.
- Pinned the backend CI runner to Ubuntu 24.04 for compatibility with the selected Python interpreter.
- Restored the normal CI workflow after an intentional validation-failure test.
- Browser Back navigation leaving the application instead of restoring previous movie discoveries.
- Movie suggestion selection requiring an additional Discover button press.
- Mobile header movement during search docking and conflicting independent sidebar transitions.
- Horizontal layout jumps during discovery exit by separating mobile vertical motion from desktop opacity-only parent transitions.

### Removed

- Removed the redundant Discover submit button from the movie search form; the Discover navigation link remains.
- Removed the legacy Streamlit runtime architecture from the v2 branch.
- Preserved the original implementation separately under `main` and the `v1.0.0` tag; no removal of the v1 release is intended.

### Security

- Added API request validation, bounded process-local rate limiting, restricted CORS configuration and generic internal error responses.
- Added frontend and backend HTTP security headers, including frontend Content Security Policy and HSTS.
- Protected local Vercel configuration and environment files through Git exclusions.
- Added Python dependency auditing and npm vulnerability scanning to CI.
- Restricted workflow token permissions to repository contents read access and supplied deployment credentials through GitHub Actions secrets.
- Configured validation dependencies to prevent deployment jobs from running when required validation fails.

### Performance

- Bounded metadata caches, concurrent upstream requests and deduplication of simultaneous requests for the same movie.
- Debounced frontend interactions and independent selected-movie metadata loading.
- Lazy-loaded About page and progressive recommendation rendering.
- Recorded development and production measurements are described in the project documentation; they are not guaranteed service-level targets.

### Release verification and known limitations

- The revision-aware deployment gate has successfully verified an earlier production revision; all four validation/deployment jobs for the latest UI merge were subsequently reported successful by the maintainer.
- An intentional CI validation failure and restoration are recorded in Git; confirm that deployment jobs were skipped in the failure run.
- The v2 branch ruleset has been configured, but effective enforcement has not been independently confirmed.
- Production homepage Lighthouse audits on 2026-12-14 recorded 100 in all four categories on desktop and mobile, before the latest UI changes. A repeat audit was reported complete after deployment; the new numerical scores are not available in this record.
- Schema.org WebApplication validation recorded zero errors and zero warnings on 2026-12-14; search engine indexing is not established.
- Local backend regression testing recorded 80 passing tests; the browser navigation checklist was reported as 12/12 passed.
- The latest UI merge and its validation were reported successful; all 10 final production regression checks were confirmed passed by the maintainer. The subsequent release-documentation merge still requires validation.
- Render cold starts, process-local caches, shared proxy rate-limiting identity, limited monitoring and non-atomic deployments remain known limitations. Automatic rollback is not implemented.
- Recommendations are content-based; no formal relevance benchmark or independent security audit is claimed.

### Development milestones

Dates below are commit dates from the supplied Git history, not formal release dates.

| Date | Commit(s) | Milestone |
| --- | --- | --- |
| 2026-12-10 | `fb9a8fe`, `8aa4e6a`, `4978149` | FastAPI backend, automated tests and React discovery interface |
| 2026-12-11 | `0354b29`, `9d77f02`, `46df172`, `97e5f9f`, `bd27bb9` | Cinematic UI, v2 restructuring, 40 recommendations, responsive navigation and performance |
| 2026-12-12 | `f3539db` | API security hardening and regression tests |
| 2026-12-13 | `1c1f111`, `728a942`, `2039d45`, `7baf7ad` | Resilience, accessibility, SEO and production configuration |
| 2026-12-14 | `54e5922`, `ca95446`, `f79ecd0`, `a355480`, `fd345d4` | Production security headers, metadata, focus fix and local configuration exclusions |
| 2026-12-14 | `402fb7f`, `1062112`, `800f70f` | CI validation, compatible runner and vulnerability scanning |
| 2026-12-14 | `319dfbb`, `5321a41` | Automated Render and Vercel deployment |
| 2026-12-14 | `3aa53c5`, `8e11b80`, `47581d8` | Intentional CI failure test, restoration and revision-aware readiness gate |

## [1.0.0]

Original stable Streamlit release, preserved under the `v1.0.0` tag. The initial release commit (`59a4e9c`) is dated 2026-12-09; the tag creation date has not been independently established.

### Added

- Streamlit-based movie recommendation interface.
- Content-based movie discovery using the TMDB movie dataset, TF-IDF and cosine similarity.
- Movie metadata and artwork integration and metadata-based recommendation explanations, as described in the existing project documentation.

[Unreleased]: https://github.com/CodeFoodiee/Noir/compare/v2.0.0...development/v2
[2.0.0]: https://github.com/CodeFoodiee/Noir/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/CodeFoodiee/Noir/tree/v1.0.0
