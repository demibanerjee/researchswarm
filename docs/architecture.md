# Architecture and ownership

| Component | Input | Output and responsibility |
|---|---|---|
| Scout | Approved seed registry, permitted outbound references | Candidate source nodes and directed edges with discovery provenance. New hosts await policy review. |
| Forager | Eligible graph and shared visit history | Budgeted source selections, costs, outcomes and timestamps. |
| Classifier | Adapter records | Normalized field candidates, evidence and explicit unknowns. |
| Verifier | Candidates, dated source evidence, canonical IDs | Deduplicated observations, lifecycle status and confidence. |
| Distributor | Verified canonical records | Validated JSON catalog, later a publication queue keyed by ID and revision. |
| Reader application | Public catalog and run summaries | Static React site. The Phase 1 preview reads the same JSON that validation checks. |

Python owns the data contract and will run scheduled discovery independently of the web host. TypeScript, Vite and Tailwind build static assets under /researchswarm/. Keep a single writer for versioned JSON snapshots while run volumes are small. NumPy sampling and NetworkX graph operations can enter with the simulator when the methods need them.

## Run boundary (planned)
Load one committed snapshot and reserve eligible nodes within a common budget. Adapters emit observations. Verify and deduplicate globally before computing per-source rewards. Stage the new graph, catalog, run metrics and event history together. Validate staged files and commit a single snapshot after success. A retry uses the same run ID and observation keys. Serialize scheduled writers, reject stale base revisions and retain the previous snapshot on failure. Keep simulation fixtures and output in experiments/, outside publication data.

## Initial files
opportunities.json is the public catalog. source_registry.json will hold source IDs, permission decisions, scope and rate limits. swarm_state.json will hold graph nodes, edges, pheromones and selection history. metrics.json will hold run summaries and the last successful run. The latter three start with empty collections. Their populated schemas are Phase 2/3 work.
