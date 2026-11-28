# Phase 2 · controlled simulation

## Reproduce the experiment

From the repository root, in the Python 3.12 environment:

    python -m pip install -e '.[test,simulation]'
    python -m experiments.simulations.run
    python -m pytest -q

The second command regenerates three full traces, summary metrics and the figure in experiments/results/phase2. Use --output with a fresh directory for an independent replay, --config with an edited trial.json for another scenario, and --resume to continue from the last completed iteration. A mismatched policy or configuration is rejected. The sensitivity command is:

    python -m experiments.simulations.sensitivity > experiments/results/phase2/sensitivity.json

![Mean pheromone by cohort and realized visit allocation](../experiments/results/phase2/adaptation.svg)

## World and information boundary

The recorded scenario uses world seed 731, policy seed 481, 100 simulated days, 32 academic sources and 12 initial sources. A connected directed ring plus random hyperlinks reveals new sources on successful fetches. Only seed metadata enters the initial graph. Discovered nodes become selectable the next day. Outcomes are deterministic functions of the world seed, source and day. Policies see the same potential observations under the same access rules. The policy receives eligible IDs, observed labels, memory and selection history. Source cohorts, hidden links and future outcomes are exclusive to the simulation adapter and post-run evaluator.

Sixteen sources initially have a 0.93 probability of returning a candidate after a successful fetch. The other sixteen have probability 0.10. On day 50 the probabilities swap. Calls are synthetic daily listings. The verifier models dated evidence, duplicate aliases, expiry and fetch failure. Reliability measures successful completed verifications, including an established expiry. Only the first verified open canonical call earns reward. Each fetch and each verification costs one request. A candidate found on the last request is logged as unverified due to budget exhaustion. Controls use exactly the same adapter and verifier. Fixed search cycles through a seed-shuffled list and appends learned sources. Random search samples uniformly without replacement each day. Only the adaptive policy uses shared pheromones to select visits.

## Recorded outcomes

| Policy | Unique verified open | Total requests | Yield per request | Visits to later-productive sources before → after |
|---|---:|---:|---:|---:|
| Adaptive | 194 | 800 | 0.2425 | 122/271 (45.0%) → 152/274 (55.5%) |
| Fixed | 176 | 800 | 0.2200 | 138/274 (50.4%) → 142/284 (50.0%) |
| Random | 181 | 800 | 0.22625 | 140/279 (50.2%) → 141/283 (49.8%) |

The adaptive policy made 545 visits and spent its other 255 requests verifying candidates. It logged 37 failed source requests, 26 failed verification requests, 35 verified expired calls and 35 budget-exhausted candidates. Its scouts made 78 visits before the shift and 75 after. The fixed control encountered four verified duplicates, all with zero additional reward. The adaptive and random traces encountered zero verified duplicates in this seed. A forced cross-source duplicate test checks both within-iteration and later rediscovery.

On day 49 the adaptive policy's mean pheromones were 0.341 for the early-productive cohort and 0.113 for the other cohort. By day 99 these means were 0.101 and 0.291. Reinforcement produced a relative preference even though both cohort means were below the initial value of 1. An exploratory measure of response time uses the first fully post-shift trailing ten-day window with a later-cohort majority sustained for five consecutive windows. The first such window ended on day 61, after 96 post-shift requests. This is a descriptive threshold selected after the run.

## Diversity and tradeoffs

Every policy visited all 32 sources and discovered all 63 distinct directed edges. Each also found verified calls in all 7 countries, 6 disciplines, 16 institutions and 4 opportunity types. The following Shannon entropies in bits describe *discoveries*, grouped by the credited source. A visit or discovery contributes one unit per dimension, divided equally across its distinct labels. An absent dimension receives one unit in the unknown stratum. Full fractional counts and separate visit distributions are in metrics.json.

| Policy | Country | Discipline | Institution | Opportunity type |
|---|---:|---:|---:|---:|
| Adaptive | 2.776 | 2.453 | 3.898 | 1.971 |
| Fixed | 2.783 | 2.468 | 3.950 | 1.998 |
| Random | 2.741 | 2.376 | 3.896 | 1.971 |

Fixed search produced slightly more evenly distributed discoveries on every axis than adaptive search. These observations support reporting coverage alongside yield. Soft diversity weights preserve selection probability but do not guarantee a minimum allocation.

## Sensitivity

On this same world and policy seed, changing only the visit-history window to 25 or 100 produced 203 or 186 unique calls. Age caps of 5 and 20 produced 213 and 194. Freshness half-lives of 15 and 60 days produced 191 and 193. Each used 800 requests. The default configuration is retained. Reusing one world for configuration selection would bias a subsequent performance estimate.

## Trace and persistence contracts

Each policy's .json.gz is ordinary compressed JSON. It contains the configuration, node admission order, dynamic edges, visits, verification counters, seen canonical IDs with first-credit provenance, current iteration and history. Every row records its RNG seed, source acquisition and verification costs, eligible IDs, selected source, branch-conditional probability, outcomes, evidence, freshness, reward and final pheromones. The scout/forager switch probability is in the config. Metrics contain daily visits and cohort means, allocation by period, discovery outcomes and four-dimensional coverage. metrics.json and sensitivity.json are simulation-only inputs suitable for a later dashboard.

The CLI checkpoints each completed iteration with a temporary file and atomic replacement on the same filesystem. A new process reconstructs the next RNG stream from policy seed, policy and day. Interrupted acquisition or an exception before replacement leaves the previous complete iteration available. Use a single writer per output directory. Checkpoint history is rewritten each iteration, which is suitable for these small trials. Concurrent writers, storage device failure and large histories require separate engineering.

## Limits and remaining questions

This experiment measures one engineered productivity shift and synthetic verification outcomes. It provides neither statistical superiority nor evidence of opportunities found online. Fixed and random are preliminary controls. Geography and discipline refer to source metadata, and cross-posted calls inherit the first credited source's labels. Candidate verification at the end of a budget window is deferred only by later rediscovery. Real queues, multilingual extraction and confidence calibration need separate evaluation.

Before the formal benchmark, choose coverage floors, a preregistered adaptation measure, a persistence model for calls that remain open across days and independent paired seeds. Before live acquisition, resolve rolling-deadline evidence and source permissions.
