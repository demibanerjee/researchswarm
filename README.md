# ResearchSwarm

An independent open-source project exploring how collective search can improve access to academic research opportunities worldwide. Founder: Debasmita Banerjee, CREOL, University of Central Florida.

## Foundation checkpoint
The repository contains a validated opportunity model, configurable experimental parameters, a static development preview and automated checks. The catalog starts empty. On the Phase 3 development branch, a bounded external RSS pilot acquired 15 candidate links in two requests including policy preflight; none is verified open. See [Phase 3 report](docs/phase3.md). The public catalog remains empty.

## Run locally
Use Python 3.12 and Node 22.12 or later in the Node 22 series. From the repository root:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e '.[test]'
    python -m engine.validate
    python -m pytest -q
    cd frontend
    npm ci
    npm run build
    npm run dev

On Windows PowerShell activate with .venv\Scripts\Activate.ps1. Open the local address printed by Vite under /researchswarm/. Run npm run preview after a build to serve the production bundle.

## Project map
| Path | Responsibility |
|---|---|
| engine/ | Python contracts, adaptive agents, acquisition and verification pilots, and validation |
| frontend/ | React, TypeScript, Vite and Tailwind development shell |
| data/ | Versioned public catalog, candidate source registry, shared state and metrics |
| experiments/ | Reserved baselines, simulations and results |
| tests/ | Contract and configuration regression tests |
| .github/workflows/ | Python checks and frontend build on pushes and pull requests |

Read the [concept](docs/concept.md), [architecture](docs/architecture.md), [algorithm](docs/algorithm.md), [data model](docs/data_schema.md), [source policy](docs/source_policy.md), [evaluation protocol](docs/evaluation.md) and [review checklist](docs/roadmap.md). See [contribution guidance](CONTRIBUTING.md) and the [Apache 2.0 license](LICENSE).

## Phase 2 review

The [simulation report](docs/phase2.md) includes the replay command, source-selection equations, single-world results and coverage tradeoffs. The engine, synthetic world and recorded traces run independently of the public catalog. With the simulation extra installed, run:

    python -m experiments.simulations.run
