# Phase 3 — partial implementation checkpoint

Status: INCOMPLETE. Do not treat this branch as a completed live experiment.

The initial registry contains 33 manually proposed candidates across continents, including three social platforms. These are discovery starting points, not verified endpoints or approved adapters. No source is admitted automatically.

Open Models explicitly describes its job data as reusable (https://open-models.org/jobs/index.html), and links to an RSS feed at https://open-models.org/jobs/index.xml. Feed retrieval and robots review were not completed in this session. Greenhouse and SmartRecruiters documentation describes posting APIs, but third-party use and employer-specific scope require separate review.

Source admission and a persistent, deduplicated URL review queue are implemented. Queue entries are not verified vacancies; the queue never retrieves a submitted URL. Exact approved URL matching is an initial conservative access boundary, not a complete HTTP security policy.

LinkedIn, X and Instagram: automated discovery unsupported; no authorized integration configured. Public links may be submitted to the local review queue, not automatically scraped.

## Live results
The initial external pilot has now run; see measured results below. No verified live opportunities have been published. The 194/176/181 comparison remains simulation-only. Do not count candidate registry entries as discovered sources or opportunities.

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

## Phase 3C — conservative structured verification checkpoint
Phase 3B network smoke and general CI passed (runs 46146116565 and 46146116513). Phase 3C adds a bounded verifier for explicitly approved official JSON/JSON-LD JobPosting detail URLs. It recognizes selected English research role titles, requires organization, publication date, future deadline and explicit application URL, and conservatively defers ambiguous records and same-day deadlines. Explicit closures, expiry and future openings are classified separately. Rolling or undated calls remain unknown; no affirmative rolling evidence adapter exists yet. A SHA-256 evidence digest and timestamp are recorded. Confidence 0.8 is a provisional rule score, not calibrated probability. Funding and other unsupported fields remain null.

Canonical IDs use operator-scoped vacancy identifiers or exact URLs; cross-source aliases with reliable shared identifiers merge provenance. Fuzzy title matching, multilingual roles, source-specific structured metadata, conflict reconciliation and periodic reverification of previously opened records remain to be implemented. The internal verified-record map is NOT the public catalog. No automatic publishing or reinforcement is performed. The caller must checkpoint queue and records atomically; this integration belongs to Phase 3D. No source is admitted into the production registry and all new tests are synthetic. A future Work audit must assess actual source semantics, verification quality, retry/error handling, security, lifecycle updates and checkpoint integration. No live real-vacancy results are claimed.

## Phase 3D — initial integrated feedback checkpoint
Phase 3C hosted general CI and network smoke passed (46146439716, 46146439714). The integrated iteration shares a request budget between acquisition and verification, reserves half for verification, and applies evaporation once after both stages. First-time verified open automatic discoveries earn freshness/confidence-weighted credit scaled by source reliability and current iteration attributable requests. Manual submissions and duplicates earn no reward. Delayed verification costs are charged in the iteration incurred; lifetime discovery cost attribution remains a Work audit item. Queue, internal records, source memory, observed candidate-link edges and history are saved together with the existing atomic checkpoint helper. A failed iteration does not replace the prior snapshot. Single writer only. Candidate edges are not approved sources and are not automatically crawled.

Tests use synthetic injected responses, check positive credit, repeat-run zero credit, evaporation, checkpoint reload, and empty registry. No real vacancy results or public catalog publication are claimed. Remaining: permission review, graph source admission, periodic reverification, retry/rate limits/caching, cross-source identity and delayed credit audit, actual live experiment and publication gate. Comprehensive Work validation remains deferred per owner instruction.

## Phase 3D correction
Initial CI: 58 passed, 1 failed (46146976918); frontend and network smoke passed. The iteration clock was captured before the candidate discovery timestamp, violating the verification-after-discovery contract. Propagate a single explicit iteration timestamp through acquisition and submission; retain the model validation. Regression test uses the same clock. Await fresh CI.

## Phase 3E bounded external pilot
Open Models explicitly permits reuse of accepted postings and advertises its RSS feed at https://open-models.org/jobs/index.html. Its listed jobs may be old. A temporary pilot-only source configuration authorizes a robots preflight and at most one feed acquisition; if robots cannot be read or disallows the feed, acquisition is skipped. No detail URLs are approved, so candidates remain pending and no positive reinforcement or public catalog writes are allowed. The workflow runs feedback tests before making network requests, prints actual metrics and uploads the isolated report/checkpoint. Workflow success alone is not evidence that acquisition succeeded; inspect report.json. Production registry stays unchanged. This is a small first real-source attempt, not the requested 50 verified opportunities or completed Phase 3E. Full source review, genuine verification, multiple productive sources and security audit remain deferred.

## Measured Phase 3E pilot results — 2026-11-28
Hosted run 46149197583 succeeded. Logs show 1 robots request, 1 feed request, robots allowed, 15 distinct candidate IDs, no verification requests, no verified open records, 0 reward and tau 1.0 to 0.9. One eligible source selected by forager with conditional probability 1.0. Artifact: https://github.com/demibanerjee/researchswarm/actions/runs/46149197583/artifacts/15265160443 . These are measured external acquisition results, not real verified vacancies or comparative performance. All three workflows at cffa570 passed. Phase 3D correction validated.

## Phase 3F — preliminary integration
Add explicitly classified test/live snapshots and a fail-closed export helper. The helper requires approved official detail evidence, explicit publication permission, canonical open records, a future deadline, verification within 24 hours, and matching queue/history provenance. It is not a cryptographic attestation of authenticity; operator review is mandatory. Synthetic snapshots default to test. Existing unclassified checkpoints are not automatically migrated. No automatic public catalog writes, no main merge. Test coverage currently checks synthetic rejection and empty live export; positive and adversarial export cases require follow-up. Phase 3 remains incomplete: 15 external candidates, zero verified open records, no production-approved sources, no comprehensive audit or multiple-source real adaptive experiment. Do not initiate formal Phase 4.

## Integration hardening checkpoint
All three workflows at 718d9f9 passed. Added positive and adversarial in-memory export tests: matching verified record, permission revocation, altered title, missing history, stale evidence. Export now checks digest syntax, timestamp agreement, decision content and actual verification event. This is not proof against forged checkpoints; trusted operator review remains required. No synthetic data is persisted or published. Formal Phase 4 remains deferred; next UI work may expose only measured aggregate pilot results and the empty verified catalog as a development preview, not a production launch.

Publication hardening CI initially found 61 passing tests and one failure: canonical record and queue evidence shared a mutable dictionary, allowing an in-memory edit to alter both. Separate them by deep copy at insertion; retain the adversarial regression test. Full security audit remains deferred.

## Optics and quantum launch scope
Owner narrowed the initial audience to optics, photonics and quantum science. Added ten proposed specialist institutional/professional sources (pending permission and endpoint review), topic shortcuts and a conservative keyword relevance filter in the frontend. The general-purpose 15-candidate pilot is not evidence of optics-specific acquisition. Backend source admission and verification remain unchanged; domain-specific extraction and live validation remain necessary. Previous Phase 5A and publication correction CI passed. No production deployment yet.

## Specialist acquisition checkpoint (2026-11-28)
Quantum Computing Jobs documents a CC BY 4.0 syndication feed at https://quantumcomputingjobs.co.uk/feeds, with visible backlink required and at most hourly polling. Added JSON Feed acquisition and a one-shot specialist pilot, using existing adaptive selection, robots preflight and exact URL admission. No third-party detail crawling, no positive reward for syndicated candidates and no automatic publication. Research title matches are triage only, not evidence of academic affiliation or vacancy status. Any future display must attribute the source and link back. Let's Employ (https://www.letsemploy.org/en/) is another candidate API, not yet reviewed or integrated. Public Pages deployment succeeded (46160431861), pinned to the approved design commit. The verified catalog is still empty. Need official detail source permission and live verification before publication, and a new tested deployment revision. No claim of 50 verified vacancies.
