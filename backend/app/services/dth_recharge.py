"""Sun Direct DTH recharge service (MOCK data only). All amounts come from plans.json."""
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SUPPORTED_PROVIDER = "Sun Direct"
SERVICE_NAME = "Sun Direct DTH recharge"


@lru_cache(maxsize=1)
def _plans() -> list:
    return json.loads((DATA_DIR / "plans.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _subscribers() -> list:
    return json.loads((DATA_DIR / "subscribers.json").read_text(encoding="utf-8"))


def list_plans(provider: str = SUPPORTED_PROVIDER, region: Optional[str] = None) -> list:
    """Plans for a provider, optionally only one regional pack family ("telugu" / "kannada")."""
    return [p for p in _plans() if p["provider"].lower() == provider.lower() and (region is None or p["region"] == region)]


def get_plan(plan_id: str) -> Optional[dict]:
    return next((p for p in _plans() if p["id"] == plan_id), None)


def find_plan_by_amount(amount: int, provider: str = SUPPORTED_PROVIDER, region: Optional[str] = None) -> Optional[dict]:
    return next((p for p in list_plans(provider, region) if p["amount"] == amount), None)


def saving_vs_monthly(plan: dict) -> int:
    """Rupees saved by this multi-month plan compared with buying the same pack month by month (0 if none)."""
    if plan["months"] <= 1:
        return 0
    monthly = next((p for p in list_plans(plan["provider"], plan["region"])
                    if p["months"] == 1 and p["hd"] == plan["hd"]), None)
    return max(0, monthly["amount"] * plan["months"] - plan["amount"]) if monthly else 0


def _norm_ref(ref: str) -> str:
    return re.sub(r"[\s\-_]", "", ref or "").upper()


def get_subscriber(ref: str) -> Optional[dict]:
    n = _norm_ref(ref)
    return next((s for s in _subscribers() if _norm_ref(s["ref"]) == n), None)


def public_plans(plans: list) -> list:
    """Plans as sent to the UI: the stored fields plus the computed saving vs month-by-month."""
    return [{**p, "saving": saving_vs_monthly(p)} for p in plans]


def default_demo_subscriber() -> dict:
    return next(s for s in _subscribers() if s.get("is_default_demo"))


def validate_selection(provider: str, plan_id: str, subscriber_ref: str):
    """Returns (ok, errors, plan, subscriber). Backend is the source of truth."""
    errors = []
    if (provider or "").strip().lower() != SUPPORTED_PROVIDER.lower():
        errors.append("Unsupported provider. This demo supports Sun Direct only.")
    plan = get_plan(plan_id)
    if plan is None:
        errors.append("Unknown plan.")
    elif plan["provider"].lower() != (provider or "").strip().lower():
        errors.append("Plan does not belong to the selected provider.")
    sub = get_subscriber(subscriber_ref)
    if sub is None:
        errors.append("Subscriber reference not found in demo data.")
    return (not errors, errors, plan, sub)


SERVICE_KEY = "dth"


def fetch(slots: dict, settings) -> "sources.SourceResult":
    """Plans for the region we're shopping in, through the same live/sample contract as the other services."""
    from . import sources
    region = slots.get("region")
    sample = list_plans(region=region)
    res = sources.fetch(SERVICE_KEY, sample, settings, params={"region": region},
                        sample_note="Sample/demo Sun Direct plans - not live offers.")
    want_hd = slots.get("hd")
    items = list(res.items)
    if want_hd is not None:
        narrowed = [p for p in items if bool(p["hd"]) == bool(want_hd)]
        if narrowed:
            items = narrowed
    want_months = slots.get("months")
    if want_months:
        narrowed = [p for p in items if p["months"] == want_months]
        if narrowed:
            items = narrowed
    res.items = sorted(items, key=lambda p: p["amount"])
    return res


def cost_per_day(plan: dict) -> int:
    """Rounded, for showing and speaking."""
    from . import advisor
    return advisor.cost_per_day(plan["amount"], plan["validity_days"])


def _cpd_exact(plan: dict) -> float:
    """Unrounded, for ranking - so a ₹699/90-day pack beats a ₹250/30-day one that merely rounds the same."""
    return float(plan["amount"]) / max(1, plan["validity_days"])


def recommend(items: list, slots: dict, lang: str):
    """The plan that costs least per day, explained with the saving and the per-day comparison."""
    from ..agent import copy as _copy
    from . import advisor, pitch
    if not items:
        return advisor.Recommendation()
    want_hd = slots.get("hd")
    pool = [p for p in items if bool(p["hd"]) == bool(want_hd)] if want_hd is not None else items
    pool = pool or items
    # cheapest per day; where two are level, the one that lasts longer (fewer trips to the shop)
    pick = advisor.best_by(pool, lambda p: (_cpd_exact(p), -p["validity_days"]))
    i = _copy.idx(lang)

    headline = _copy.PITCH["recommend"][i].format(pack=pitch.pack_phrase(pick, lang), amt=pick["amount"],
                                                  cpd=cost_per_day(pick))
    why = ""
    saving = saving_vs_monthly(pick)
    if saving:
        why += _copy.PITCH["save"][i].format(full=pick["amount"] + saving, s=saving).strip()
    rival = advisor.runner_up(pool, pick, lambda p: (_cpd_exact(p), -p["validity_days"]))
    if rival and cost_per_day(rival) > cost_per_day(pick):
        why += _copy.PITCH["cheaper_per_day"][i].format(other=rival["amount"],
                                                        diff=cost_per_day(rival) - cost_per_day(pick))
    if want_hd is None and not pick["hd"]:
        hd = advisor.best_by([p for p in items if p["hd"]], lambda p: cost_per_day(p))
        if hd and hd["amount"] > pick["amount"]:
            why += _copy.PITCH["hd_note"][i].format(hd=hd["amount"], diff=hd["amount"] - pick["amount"])
    return advisor.Recommendation(option=pick, headline=headline, reason=why.strip(), runner_up=rival,
                                  metrics={"cost_per_day": cost_per_day(pick), "saving": saving})


def card(plan: dict, lang: str) -> dict:
    from ..agent import copy as _copy
    from . import pitch
    i = _copy.idx(lang)
    lines = [pitch.pack_phrase(plan, lang), pitch.channel_list(plan, lang),
             _copy.PITCH["recommend"][i].format(pack="", amt=plan["amount"], cpd=cost_per_day(plan)).strip()]
    saving = saving_vs_monthly(plan)
    if saving:
        lines.append(_copy.PITCH["save"][i].format(full=plan["amount"] + saving, s=saving).strip())
    return {
        "id": plan["id"],
        "service": SERVICE_KEY,
        "price": plan["amount"],
        "title": f"₹{plan['amount']}",
        "subtitle": pitch.pack_phrase(plan, lang),
        "lines": [l for l in lines[1:] if l],
        "meta": {"months": plan["months"], "hd": plan["hd"], "validity_days": plan["validity_days"],
                 "saving": saving, "cost_per_day": cost_per_day(plan), "region": plan["region"],
                 "channels": plan["channels"]},
    }


def cards(items: list, lang: str) -> list:
    return [card(p, lang) for p in items]


def build_summary(plan: dict, sub: dict, mode: str, payee: Optional[dict] = None) -> dict:
    if mode == "upi_intent" and payee:
        disclosure = (f"You will pay {payee['name']} ({payee['vpa']}) inside your UPI app. "
                      "Opening the UPI app does not by itself prove payment or complete the recharge.")
    else:
        disclosure = "DEMO MODE - simulated payment. No money will be transferred and no real recharge happens."
    return {
        "service": SERVICE_NAME,
        "service_key": SERVICE_KEY,
        "details": [
            ("Account", f"{sub['ref']} ({sub['name']})"),
            ("Pack", f"{plan['name']}, {plan['validity_days']} days"),
        ],
        "account_ref": sub["ref"],
        "account_name": sub["name"],
        "plan_id": plan["id"],
        "plan_name": plan["name"],
        "amount": plan["amount"],
        "validity_days": plan["validity_days"],
        "mode": mode,
        "payee": payee,
        "disclosure": disclosure,
        "data_notice": "Sample/demo plan data - not a live Sun Direct offer.",
    }
