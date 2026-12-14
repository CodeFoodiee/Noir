# Known Limitations

Noir v2 is a cloud-deployed movie discovery application in its v2.0.0 edition. This document records intentional scope boundaries, operational constraints and unresolved verification tasks. It does not imply that every limitation is a confirmed defect or that a future improvement has been implemented.

## 1. Machine learning and catalogue

| Limitation | Impact | Future direction |
| --- | --- | --- |
| Content-based TF-IDF and cosine similarity | Recommendations reflect textual overlap, not individual viewing preferences or collective behaviour | Hybrid and collaborative recommendations |
| Static catalogue of 4,803 processed movies | New films and titles absent from the dataset cannot be discovered as recommendation candidates | Versioned catalogue refresh and ingestion pipeline |
| English-oriented feature representation | Language variation, synonyms and nuanced semantic relationships may be missed | Multilingual semantic embeddings and retrieval |
| Positive-similarity filtering | A request for 40 recommendations can return fewer if insufficient positive matches exist | Evaluate candidate coverage and ranking strategies |
| Metadata intersection explanations | Shared genres, cast, directors and keywords are descriptive, not exact causal attributions of TF-IDF scores | More faithful feature-level explanations |
| No formal relevance benchmark | No defensible accuracy, Precision@K, Recall@K or NDCG claim | Curated relevance labels, baseline comparison and offline evaluation |

Cosine similarity is not a probability of enjoyment. Live TMDB enrichment does not expand or retrain the fixed recommendation catalogue. The notebooks and saved outputs document development experiments; they are not a reproducible relevance evaluation by themselves. See [Machine learning methodology](MACHINE_LEARNING.md).

## 2. Product scope

- No accounts, authentication, watchlists, persistent ratings or viewing-history personalization.
- No collaborative filtering, conversational AI or streaming availability guarantees.
- No persistent database or cross-device preference synchronization.
- The current frontend supports movie discovery and an About view; it is not a full movie catalogue management platform.

## 3. External metadata and resilience

TMDB is a runtime dependency for posters, backdrops, overview, rating, release date, runtime and genres. Its availability, catalogue changes and upstream rate limits are outside Noir's control. Local ranking and explanations can remain available even when live enrichment fails.

The combined discovery endpoint can return HTTP 200 with `details: null` for individual movies. The standalone details endpoint returns 503 for known catalogue movies whose upstream information cannot be retrieved; unknown local catalogue IDs return 404. A successful health check indicates loaded models and service readiness, not successful TMDB requests.

The frontend provides a manual recovery action for missing metadata. It retries missing recommendations sequentially and stops on rate-limit, offline or network errors; recovery does not guarantee all records become available. It merges recovered details only if the original discovery response remains current. The inspected URL-routing implementation cancels recovery on selected-movie changes (including returning home) and unmount; stale discovery results are also guarded against. Browser cancellation does not guarantee cancellation of synchronous backend work.

TMDB 404/410 records are negatively cached for one hour; connection failures are cached for 30 seconds. A retry may therefore remain unsuccessful until the relevant cache expires. HTTP timeouts and retries are per operation, not an absolute end-to-end latency guarantee. The frontend Axios timeout is 60 seconds. Aborting a browser request does not necessarily cancel backend work already underway.

## 4. Hosting and performance

### Current infrastructure

| Component | Recorded configuration |
| --- | --- |
| Backend | Render free instance, 512 MB RAM, 0.15 CPU, one Uvicorn worker |
| Frontend | Vercel Hobby, static React/Vite build |
| Persistence | No external database or distributed cache |

These are the project's recorded hosting settings, not a promise of provider capacity or future plan terms. Free-tier backend instances may sleep after inactivity, resulting in cold-start delay. Single-worker operation and limited CPU/RAM constrain concurrent throughput. No production load test or sustained resource profile has been established.

### Recorded measurements

| Scenario | Observed latency |
| --- | ---: |
| Production discovery, 40 results, initial recorded request | 6.153 s |
| Production request following inactivity (likely cold start) | 36.429 s |
| Production warm requests, four-sample mean | 144.576 ms |
| Local warm discovery, five-sample mean | 2.794 ms |

These are historical development observations, not controlled load-test results, percentiles or service-level guarantees. Network, upstream metadata, cache state, hardware and request parameters affect latency. The post-inactivity observation is consistent with a cold start but does not isolate its cause. Local process RSS was observed around 244–246 MiB at baseline and about 259 MiB at peak; production RSS has not been verified. Do not extrapolate local memory measurements to production capacity.

## 5. Process-local state and scaling

| State | Current bound | Limitation |
| --- | --- | --- |
| Recommendation rankings | 256 LRU entries | Lost at shutdown/restart |
| Explanation results | 1,024 LRU entries | Process-local; no shared invalidation |
| Loaded explanation metadata | One cached object | Dataset changes require reload |
| Successful TMDB metadata | 1,024 entries, 24-hour TTL | May be stale and lost on restart |
| TMDB connection failures | 1,024 entries, 30-second TTL | Temporary failures may suppress immediate retries |
| TMDB negative records | 1,024 entries, one-hour TTL | Recovered upstream records may remain unavailable temporarily |
| Rate-limit histories | 10,000 keys, 60-second TTL | Eviction and restart reset history |
| TMDB concurrency | Eight slots per process | Multiple processes multiply aggregate concurrency |

Adding workers would duplicate model memory and cache state. Distributed rate limiting, shared cache storage and resource measurement should precede horizontal scaling. Cache capacities count entries rather than guaranteeing a fixed byte footprint.

## 6. Security and trust boundaries

- The API is public and unauthenticated. CORS does not prevent direct non-browser requests.
- Rate limiting uses the observed client host. Production proxy tests have shown private proxy addresses rather than independently verified public client addresses; unrelated users may share quotas. Do not blindly trust arbitrary forwarded headers. Establish a documented trusted-proxy boundary before claiming per-client enforcement.
- Application-level limits are not a complete denial-of-service defense. Health and non-API paths are outside the endpoint limiter.
- The frontend CSP permits inline styles, and dependency scans cannot establish the absence of vulnerabilities.
- Pickle artifacts must come from trusted sources. No untrusted model upload or loading should be introduced.
- No independent penetration test or formal security certification has been completed.

See the [Security policy](../SECURITY.md) for controls and private reporting instructions.

## 7. Deployment and operations

Backend and frontend deployment are sequential but non-atomic. If Render succeeds and Vercel fails, the new backend may serve the old frontend. Maintain backward-compatible API changes when possible. Automatic rollback is absent; recovery requires identifying known-good revisions and deliberately redeploying both compatible components. A workflow cancellation does not guarantee cancellation of a provider deployment already triggered.

The current workflow has no path filters, so documentation-only merges into `development/v2` also trigger production deployment. GitHub Actions major-version references and unpinned audit/development dependencies can introduce future build variability. The exact-revision health gate has verified earlier deployments; the latest UI merge workflow was reported successful. The release-documentation merge needs its own revision check.

Production resource monitoring is limited on the recorded hosting plan. Provider logs and the public health endpoint are available operational signals, not continuous uptime monitoring, alerting or a service-level agreement.

## 8. Release verification checklist

The following checklist distinguishes earlier recorded evidence and maintainer confirmations from checks still required for the final tagged revision:

- [ ] Confirm latest backend and frontend validation jobs pass after the documentation changes.
- [ ] Confirm the Render health response contains the expected deployed commit and a positive movie count; verify the readiness gate succeeds before the Vercel job.
- [ ] Confirm intentional validation failure prevented both deployment jobs and did not create provider deployments.
- [ ] Confirm the configured branch ruleset is actually enforced under the private repository's GitHub plan. Continue pull-request discipline even if unavailable.
- [ ] Confirm Render automatic deployments and Vercel Git integration do not bypass the CI pipeline.
- [x] Latest UI production regression: 10/10 checks confirmed by maintainer. Repeat a brief smoke test after the release-documentation deployment.
- [x] Earlier desktop/mobile homepage Lighthouse scores: 100 in all four categories; Schema.org validation: zero errors and warnings.
- [ ] Record exact scores from the reported completed repeat Lighthouse audit and verify the corresponding screenshot paths.
- [ ] Verify documentation links, environment examples and absence of secrets in the release diff.

Earlier manual accessibility and production smoke checks and local performance measurements are useful evidence, but do not replace validation of the final release revision. Production load testing and precise resource monitoring may remain explicitly deferred rather than blocking the release if the maintainer accepts the risk.

## 9. Future roadmap

The planned progression is not a release commitment: v3 focuses on accounts, persistent preferences and watchlists; v4 on hybrid recommendations, embeddings and ML operations; v5 on conversational film discovery; v6 on broader mobile/social features and scalability. Prioritize reliable catalogue ingestion, relevance evaluation, trusted client identification, shared state, observability and safe deployment recovery before expanding production scale.
