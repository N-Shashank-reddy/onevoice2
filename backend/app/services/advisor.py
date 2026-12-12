"""Shared machinery for the advice engine.

Every recommendation in OneVoice is produced by deterministic Python from the backend's own data: cost per day,
data per day, savings against buying month by month, fare vs journey time, ticket price vs format. The LLM (when
one is configured at all) never sees these numbers and never chooses an option - it only labels intent.

Each service module computes its own `recommend(...)` using these helpers and explains the choice with the very
numbers that drove it, so the spoken reason and the figures on the card can never disagree.
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Recommendation:
    option: Optional[dict] = None
    reason: str = ""                       # the "why", already in the user's language
    headline: str = ""                     # the "take this one" sentence
    runner_up: Optional[dict] = None
    metrics: dict = field(default_factory=dict)

    @property
    def option_id(self) -> Optional[str]:
        return self.option["id"] if self.option else None

    def text(self, lead: str = "") -> str:
        parts = [p for p in (self.headline, self.reason) if p]
        if not parts:
            return ""
        return (lead + " ".join(parts)).strip()


def cost_per_day(price: float, days: int) -> int:
    """Rupees per day, rounded to the nearest rupee (never 0, so the spoken sentence always has a number)."""
    if not days:
        return int(round(price))
    return max(1, int(round(float(price) / days)))


def best_by(items: list, key, reverse: bool = False):
    """Lowest (or with reverse=True, highest) `key`, stable for ties."""
    if not items:
        return None
    return sorted(items, key=key, reverse=reverse)[0]


def runner_up(items: list, chosen: dict, key, reverse: bool = False):
    others = [i for i in items if i["id"] != chosen["id"]]
    return best_by(others, key, reverse)


def hours_minutes(total_min: int):
    return divmod(int(total_min or 0), 60)
