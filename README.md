# ResearchSwarm

**Collective intelligence for the global optics, photonics and quantum research community.**

[Visit the website](https://demibanerjee.github.io/researchswarm/) · [Active development branch](https://github.com/demibanerjee/researchswarm/tree/phase3-live-discovery) · [Apache-2.0 license](LICENSE)

[![ResearchSwarm website design preview](docs/assets/website-preview.svg)](https://demibanerjee.github.io/researchswarm/)

*Illustrated preview of the deployed visual design, not a browser screenshot.*

ResearchSwarm is an independent, open-source research project founded by **Debasmita Banerjee** (CREOL, University of Central Florida). It investigates whether nature-inspired collective search can improve discovery of academic research opportunities, including informal announcements from researchers and laboratories on publicly indexed social media.

## How it works

Scout and forager agents adaptively select discovery sources and search queries. Candidate URLs are deduplicated and queued for verification. The academic acquisition engine supports positive reinforcement for unique, verified open opportunities; persistent social-search feedback is still under development. No direct unauthorized social scraping is used.

## Recorded development milestones

| Experiment | Result |
|---|---|
| [General-purpose RSS pilot](https://github.com/demibanerjee/researchswarm/actions/runs/46149197583) | 15 candidate links |
| [Specialist quantum feed pilot](https://github.com/demibanerjee/researchswarm/actions/runs/46161446908) | 50 candidates, 9 research-title matches |
| [Live social search pilot](https://github.com/demibanerjee/researchswarm/actions/runs/46165979674) | 20 unique pending social URLs, 3 successful queries |
| [Website deployment](https://github.com/demibanerjee/researchswarm/actions/runs/46160431861) | GitHub Pages preview deployed |

The experiments above are preliminary, not evidence of real-world superiority. The social pilot did not establish coverage per platform or confirm vacancy relevance. There are currently **zero independently verified open opportunities** in the public catalog.

## Research and development

The default branch preserves the simulation checkpoint and manual deployment workflows. The [development branch](https://github.com/demibanerjee/researchswarm/tree/phase3-live-discovery) contains the current acquisition, verification, social-search and React website implementation. The published website is pinned to the tested design revision.

Read the [simulation report](docs/phase2.md), [live acquisition report](https://github.com/demibanerjee/researchswarm/blob/phase3-live-discovery/docs/phase3.md), [social scouting notes](https://github.com/demibanerjee/researchswarm/blob/phase3-live-discovery/docs/social-scouting.md), and [architecture](docs/architecture.md).

Next milestones: independent vacancy verification, durable social swarm feedback, multi-source benchmarking, and scheduled publication. Contributions and [source suggestions](https://github.com/demibanerjee/researchswarm/issues/new) are welcome.

## Run locally

Check out the active development branch for the current preview:

```sh
git clone -b phase3-live-discovery https://github.com/demibanerjee/researchswarm.git
cd researchswarm
python -m pip install -e '.[test,simulation]'
python -m pytest -q
cd frontend
npm ci
npm run dev
```

Python 3.12 and Node 22.12+ (22 series). Never commit API credentials. See [contribution guidance](CONTRIBUTING.md).
