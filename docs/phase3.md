# Phase 3 — partial implementation checkpoint

Status: INCOMPLETE. Do not treat this branch as a completed live experiment.

The initial registry contains 33 manually proposed candidates across continents, including three social platforms. These are discovery starting points, not verified endpoints or approved adapters. No source is admitted automatically.

Open Models explicitly describes its job data as reusable (https://open-models.org/jobs/index.html), and links to an RSS feed at https://open-models.org/jobs/index.xml. Feed retrieval and robots review were not completed in this session. Greenhouse and SmartRecruiters documentation describes posting APIs, but third-party use and employer-specific scope require separate review.

Source admission and a persistent, deduplicated URL review queue are implemented. Queue entries are not verified vacancies; the queue never retrieves a submitted URL. Exact approved URL matching is an initial conservative access boundary, not a complete HTTP security policy.

LinkedIn, X and Instagram: automated discovery unsupported; no authorized integration configured. Public links may be submitted to the local review queue, not automatically scraped.

## Live results
No live acquisition engine run has occurred. No live opportunity or performance data have been written. The 194/176/181 comparison remains simulation-only. Do not count candidate registry entries as discovered sources or opportunities.

## Remaining
- Verify source terms, robots policy, exact URLs and rate limits.
- Build secure HTTP transport, adapters, extraction, evidence-based verification and lifecycle checks.
- Integrate multiple candidates and actual costs with the existing selection and reward logic.
- Maintain verification queue and canonical publication records in one atomic live snapshot.
- Conduct multiple live iterations, report measured results and validate catalog.
- Run full tests and frontend build, verify hosted CI.
- Update README and roadmap only after acceptance.

## Phase 3B incremental checkpoint (2026-11-28)
The user requested small incremental implementation and smoke tests in chat, with comprehensive validation deferred to Work. Do not mark Phase 3 complete on this basis.

Added bounded RSS/Atom, JSON job-list and HTML JobPosting adapters; HTTPS transport with exact URL admission, public-IP DNS checks, TLS validation, byte limits, timeout and no redirects; and a candidate-only pilot that reuses Phase 2 adaptive selection and pheromone evaporation. Added offline fixture tests. No positive reward is given before verification. Previous Phase 3A hosted CI passed (run 46144037319). Latest tests require separate CI verification.

All registry entries remain pending. Open Models publishes an explicit reuse statement at https://open-models.org/jobs/index.html; its feed access policy remains to be checked. No live results claimed. Further work: source-specific approval, persistent pilot CLI and unified checkpoint, rate limiting/caching/retry policy, content-type validation, source graph expansion, verification and positive reward, live network smoke test. Security review of transport and untrusted input is required before production deployment.

## Minimal network smoke test
The project owner authorized using a small test source. The owned public GitHub fixture at tests/fixtures/public_smoke.json is deliberately synthetic. The separate acquisition-smoke workflow makes one HTTPS request to this fixture, runs the actual adaptive acquisition pilot, and asserts a single pending candidate with zero reward. It does not access or publish a real vacancy, alter the production registry, or write the public catalog. The workflow must pass before network transport is considered smoke-tested. A later Work audit must review source permissions, security and real vacancy verification.
