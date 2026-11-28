# Evaluation protocol (planned)

Generate a synthetic, time-indexed graph with a known event table, duplicate announcements, closures and a midpoint change in productive sources. Give each policy the same seed nodes, linked-source visibility rules, access limits, verification process and total request budget. Randomize the fixed baseline's initial source order once per paired world and cycle that order, appending newly discovered sources in stable order. Random samples eligible sources uniformly. Adaptive uses the configured scout/forager mixture. Never let a policy inspect unseen nodes or future events.

Use at least 30 paired world seeds and independent policy RNG streams. Record seeds, configuration, revision and complete event logs. Compare paired differences and bootstrap intervals across worlds. Report negative and null differences.

| Quantity | Definition |
|---|---|
| Verified yield | Unique canonical, verified open opportunities / all requests, including verification, errors and retries |
| Precision | Confirmed true discoveries / reviewed discoveries, with sample count and review procedure |
| Delay | Discovery time minus first availability; report undiscovered count separately |
| Duplication and expiry | Duplicate or expired observations / all candidate observations, separately |
| Coverage | Distinct visited sources and fraction of eligible sources in the simulated world |
| Diversity | Distinct strata and Shannon entropy per dimension, with unknown counts |
| Cost | Request count, elapsed runtime and CPU time per run |
| Adaptation | Post-change yield by fixed request window and visits allocated to newly productive sources |

Define rates with zero denominators as unavailable. Report simulated recall against the ground-truth event table. Live recall needs an independent, defensible denominator. Use an ablation with reinforcement disabled to distinguish the effect of memory from diversity sampling. No benchmark results exist at this checkpoint.
