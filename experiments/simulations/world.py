"""Synthetic oracle. Outcomes are keyed by world/day/source, independent of policy order."""

import random
from dataclasses import dataclass

from engine.config.simulation import WorldConfig


@dataclass(frozen=True)
class Page:
    links: dict
    candidate: str | None


class World:
    def __init__(self, config: WorldConfig):
        self.config = config
        self.ids = [f"s{i:03}" for i in range(config.sources)]
        rng = random.Random(config.seed)
        shuffled = self.ids.copy()
        rng.shuffle(shuffled)
        self.early = set(shuffled[: int(len(shuffled) * config.early_fraction)])
        self.seed_ids = shuffled.copy()
        rng.shuffle(self.seed_ids)
        self.labels = {}
        self.links = {}
        fields = config.disciplines
        for i, source in enumerate(self.ids):
            disciplines = [fields[i % len(fields)]]
            if i % config.multilabel_interval == 0:
                disciplines.append(fields[(i + 1) % len(fields)])
            self.labels[source] = {
                "country": [config.countries[i % len(config.countries)]],
                "discipline": disciplines,
                "institution": [
                    f"Simulated institute {i // config.sources_per_institution}"
                ],
                "category": [config.categories[i % len(config.categories)]],
            }
            self.links[source] = sorted(
                {
                    self.ids[(i + 1) % len(self.ids)],
                    *(rng.choice(self.ids) for _ in range(config.extra_links)),
                }
            )

    def seeds(self):
        return {s: self.labels[s] for s in self.seed_ids[: self.config.visible]}

    def _rng(self, *parts):
        return random.Random(":".join(map(str, (self.config.seed, *parts))))

    def fetch(self, source, day):
        c = self.config
        rng = self._rng("fetch", source, day)
        if rng.random() < c.fetch_failure:
            return None
        hot = (source in self.early) == (day < c.shift)
        candidate = None
        if rng.random() < (c.hot_probability if hot else c.cold_probability):
            # Several announcements can point to the same canonical call.
            origin = "shared" if rng.random() < c.duplicate_probability else source
            candidate = f"call-{day}-{origin}"
        return Page({s: self.labels[s] for s in self.links[source]}, candidate)

    def verify(self, candidate, source, day):
        if self._rng("verify", source, day).random() < self.config.verification_failure:
            return None
        rng = self._rng("record", candidate)
        age = rng.randint(0, self.config.max_age)
        published = (
            None if rng.random() < self.config.unknown_date_probability else day - age
        )
        return {
            "canonical": candidate,
            "published": published,
            "status": "expired"
            if rng.random() < self.config.expired_probability
            else "open",
            "confidence": rng.uniform(self.config.confidence_min, 1),
        }
