"""Mobile prepaid recharge (SAMPLE data). Every price, validity and benefit is looked up here, never taken
from the client or from speech, and the recommendation is computed from the numbers in mobile_plans.json.
"""
from typing import Optional

from ..agent import copy_services as cs
from ..agent.numbers import fmt_num
from . import advisor
from . import sources

SERVICE_KEY = "mobile"
SERVICE_NAME = "Mobile prepaid recharge"
DATA_FILE = "mobile_plans.json"
DEMO_NUMBER = "9876500001"
OTT_BENEFITS = {"jiohotstar", "jiotv", "xstream", "vi_movies"}

# duration buckets the user can ask for
SHORT, MEDIUM, YEAR = "short", "medium", "year"


def _db() -> dict:
    return sources.load_json(DATA_FILE)


def operators() -> list:
    return _db()["operators"]


def operator_ids() -> list:
    return [o["id"] for o in operators()]


def operator(op_id: str) -> Optional[dict]:
    return next((o for o in operators() if o["id"] == op_id), None)


def operator_name(op_id: str, lang: str) -> str:
    o = operator(op_id)
    return cs.local(o["name"], lang) if o else (op_id or "")


def circles() -> list:
    return _db()["circles"]


def circle_name(circle_id: str, lang: str) -> str:
    c = next((c for c in circles() if c["id"] == circle_id), None)
    return cs.local(c["name"], lang) if c else (circle_id or "")


def benefit_name(key: str, lang: str) -> str:
    return cs.local(_db()["benefit_labels"].get(key, {}), lang)


def _all_plans() -> list:
    return _db()["plans"]


def get_plan(plan_id: str) -> Optional[dict]:
    return next((p for p in _all_plans() if p["id"] == plan_id), None)


def bucket(plan: dict) -> str:
    d = plan["validity_days"]
    return SHORT if d <= 31 else (MEDIUM if d <= 180 else YEAR)


def data_per_day(plan: dict) -> float:
    if plan.get("data_per_day_gb"):
        return float(plan["data_per_day_gb"])
    total, days = plan.get("total_data_gb") or 0, plan["validity_days"] or 1
    return round(float(total) / days, 2)


def _cpd_exact(plan: dict) -> float:
    """Unrounded cost per day, used for ranking so near-ties are broken by the real numbers."""
    return float(plan["price"]) / max(1, plan["validity_days"])


def metrics(plan: dict) -> dict:
    return {
        "cost_per_day": advisor.cost_per_day(plan["price"], plan["validity_days"]),
        "data_per_day": data_per_day(plan),
        "total_data_gb": plan.get("total_data_gb") or 0,
        "has_ott": bool(set(plan.get("benefits", [])) & OTT_BENEFITS),
    }


def fetch(slots: dict, settings) -> sources.SourceResult:
    """Plans for the chosen operator and circle, narrowed by the duration the user asked for."""
    op = slots.get("operator")
    circle = slots.get("circle") or "ap-ts"
    sample = [p for p in _all_plans()
              if (op is None or p["operator"] == op) and circle in p["circles"]]
    res = sources.fetch(SERVICE_KEY, sample, settings,
                        params={"operator": op, "circle": circle},
                        sample_note=_db()["notice"])
    items = list(res.items)
    want = slots.get("duration")
    if want:
        narrowed = [p for p in items if bucket(p) == want]
        if narrowed:
            items = narrowed
    res.items = sorted(items, key=lambda p: (p["price"]))
    return res


# ----------------------------------------------------------------------------------- the advice rules
def recommend(items: list, slots: dict, lang: str) -> advisor.Recommendation:
    """Deterministic: usage decides the rule, the numbers decide the plan, and the reason quotes those numbers."""
    if not items:
        return advisor.Recommendation()
    usage = slots.get("usage")

    if usage == "ott":
        pool = [p for p in items if metrics(p)["has_ott"]] or items
        pick = advisor.best_by(pool, lambda p: (_cpd_exact(p), p["price"]))
    elif usage == "calls":
        # calls are unlimited everywhere here, so the honest advice is "pay the least per day"
        pick = advisor.best_by(items, lambda p: (_cpd_exact(p), p["price"]))
    elif usage == "data":
        # most data per rupee, then cheaper per day as the tie-break
        pick = advisor.best_by(items, lambda p: (-(metrics(p)["total_data_gb"] / max(p["price"], 1)),
                                                 _cpd_exact(p)))
    else:
        workable = [p for p in items if metrics(p)["data_per_day"] >= 1.5] or items
        pick = advisor.best_by(workable, lambda p: (_cpd_exact(p), p["price"]))

    m = metrics(pick)
    op_name = operator_name(pick["operator"], lang)
    # a long-validity pack with a data *bundle* (no per-day quota) must not be described as "0.07 GB a day"
    if pick.get("data_per_day_gb"):
        headline = cs.t("mobile", "pick_data", lang, amt=pick["price"], d=fmt_num(pick["data_per_day_gb"]),
                        v=pick["validity_days"], c=m["cost_per_day"])
    else:
        headline = cs.t("mobile", "pick_total", lang, amt=pick["price"], v=pick["validity_days"],
                        t=fmt_num(m["total_data_gb"]), c=m["cost_per_day"])

    if usage == "calls":
        why = cs.t("mobile", "why_calls", lang, c=m["cost_per_day"])
    elif usage == "ott" and m["has_ott"]:
        ott = ", ".join(benefit_name(b, lang) for b in pick["benefits"] if b in OTT_BENEFITS)
        why = cs.t("mobile", "why_ott", lang, ott=ott)
    elif pick.get("data_per_day_gb"):
        why = cs.t("mobile", "why_data", lang, d=fmt_num(pick["data_per_day_gb"]))
    else:
        why = cs.t("mobile", "why_calls", lang, c=m["cost_per_day"])

    # ... and one comparison, so the advice is grounded in a second number the user can check
    rival = advisor.runner_up(items, pick, lambda p: (_cpd_exact(p), p["price"]))
    if rival:
        diff = metrics(rival)["cost_per_day"] - m["cost_per_day"]
        if diff > 0:
            why += cs.t("mobile", "why_cheaper", lang, other=rival["price"], diff=diff)
    saving = long_pack_saving(pick)
    if saving > 0:
        why += cs.t("mobile", "why_longer", lang, v=pick["validity_days"], save=saving)

    return advisor.Recommendation(option=pick, headline=headline, reason=why, runner_up=rival,
                                  metrics={**m, "operator_name": op_name})


def long_pack_saving(plan: dict) -> int:
    """Rupees saved against repeatedly buying the operator's cheapest ~1-month pack with the same data per day.

    Only for packs that have a per-day quota: a long-validity *data bundle* (e.g. 24 GB over a year) is not a
    like-for-like swap for thirteen 1 GB/day packs, so we say nothing rather than quote a misleading saving."""
    if plan["validity_days"] <= 31 or not plan.get("data_per_day_gb"):
        return 0
    same_op = [p for p in _all_plans() if p["operator"] == plan["operator"] and p["validity_days"] <= 31
               and data_per_day(p) >= data_per_day(plan) - 0.01]
    monthly = advisor.best_by(same_op, lambda p: p["price"])
    if not monthly:
        return 0
    repeats = max(1, round(plan["validity_days"] / monthly["validity_days"]))
    return max(0, monthly["price"] * repeats - plan["price"])


# ----------------------------------------------------------------------------------- presentation
def lines(plan: dict, lang: str) -> list:
    m = metrics(plan)
    out = []
    if plan.get("data_per_day_gb"):
        out.append(cs.t("mobile", "line_per_day", lang, d=fmt_num(plan["data_per_day_gb"]), v=plan["validity_days"]))
    else:
        out.append(cs.t("mobile", "line_total", lang, t=fmt_num(plan.get("total_data_gb") or 0), v=plan["validity_days"]))
    if plan.get("unlimited_calls"):
        out.append(cs.t("mobile", "line_calls", lang, sms=plan.get("sms_per_day", 100)))
    extras = [benefit_name(b, lang) for b in plan.get("benefits", []) if b in OTT_BENEFITS or b in
              {"night_data", "weekend_data", "rollover", "apollo", "cheapest"}]
    if extras:
        out.append(", ".join(extras))
    out.append(cs.t("mobile", "line_cpd", lang, c=m["cost_per_day"]))
    return out


def card(plan: dict, lang: str) -> dict:
    m = metrics(plan)
    return {
        "id": plan["id"],
        "service": SERVICE_KEY,
        "price": plan["price"],
        "title": f"₹{plan['price']}",
        "subtitle": operator_name(plan["operator"], lang),
        "lines": lines(plan, lang),
        "meta": {"validity_days": plan["validity_days"], "data_per_day": m["data_per_day"],
                 "cost_per_day": m["cost_per_day"], "has_ott": m["has_ott"], "operator": plan["operator"]},
    }


def cards(items: list, lang: str) -> list:
    return [card(p, lang) for p in items]


def summary_line(plan: dict, lang: str) -> str:
    return ", ".join(lines(plan, lang)[:2])


def build_summary(plan: dict, slots: dict, mode: str, payee: Optional[dict] = None) -> dict:
    number = slots.get("phone") or DEMO_NUMBER
    if mode == "upi_intent" and payee:
        disclosure = (f"You will pay {payee['name']} ({payee['vpa']}) inside your UPI app. "
                      "Opening the UPI app does not by itself prove payment or recharge the number.")
    else:
        disclosure = "DEMO MODE - simulated payment. No money moves and no real recharge happens."
    op = operator(plan["operator"]) or {}
    return {
        "service": SERVICE_NAME,
        "service_key": SERVICE_KEY,
        "account_ref": number,
        "account_name": cs.local(op.get("name", {}), "en") + " prepaid",
        "plan_id": plan["id"],
        "plan_name": f"₹{plan['price']} pack, {plan['validity_days']} days",
        "amount": plan["price"],
        "validity_days": plan["validity_days"],
        "mode": mode,
        "payee": payee,
        "disclosure": disclosure,
        "data_notice": "Sample/demo pack data - not a live operator tariff. No recharge is actually sent.",
        "details": [
            ("Number", number),
            ("Operator", cs.local(op.get("name", {}), "en")),
            ("Pack", f"₹{plan['price']} / {plan['validity_days']} days"),
        ],
    }


def validate_selection(plan_id: str, slots: dict):
    errors = []
    plan = get_plan(plan_id)
    if plan is None:
        errors.append("Unknown mobile pack.")
    if not (slots.get("phone") or "").isdigit() or len(slots.get("phone") or "") != 10:
        errors.append("A 10-digit mobile number is required.")
    return (not errors, errors, plan)
