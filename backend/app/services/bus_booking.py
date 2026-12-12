"""Intercity bus search (SAMPLE data, demo only).

No seat is ever held and no ticket is issued: the flow ends in a clearly-labelled demo payment or a described
handoff. Fares, timings, ratings and seat counts come from buses.json; the "best for you" bus is computed from
those numbers by `recommend()` below.
"""
from typing import Optional

from ..agent import copy_services as cs
from . import advisor
from . import sources

SERVICE_KEY = "bus"
SERVICE_NAME = "Bus ticket (demo)"
DATA_FILE = "buses.json"
DEFAULT_SEATS = 1
MAX_SEATS = 6
DATES = ("today", "tomorrow", "day_after")

# How the value rule trades money against time and comfort (documented so the advice can be checked by hand):
RUPEES_PER_EXTRA_MINUTE = 2      # an extra minute on the road is "worth" ₹2
RATING_WEIGHT = 120              # one whole rating point is "worth" ₹120


def _db() -> dict:
    return sources.load_json(DATA_FILE)


def places() -> list:
    return _db()["places"]


def place(place_id: str) -> Optional[dict]:
    return next((p for p in places() if p["id"] == place_id), None)


def place_name(place_id: str, lang: str) -> str:
    p = place(place_id)
    return cs.local(p["name"], lang) if p else (place_id or "")


def routes() -> list:
    return _db()["routes"]


def origins() -> list:
    seen = []
    for r in routes():
        if r["from"] not in seen:
            seen.append(r["from"])
    return seen


def destinations(from_id: str) -> list:
    return [r["to"] for r in routes() if r["from"] == from_id]


def route_labels(lang: str, limit: int = 4) -> str:
    out = [f"{place_name(r['from'], lang)} – {place_name(r['to'], lang)}" for r in routes()[:limit]]
    return ", ".join(out)


def get_bus(bus_id: str) -> Optional[dict]:
    return next((b for b in _db()["buses"] if b["id"] == bus_id), None)


def date_label(date_key: str, lang: str) -> str:
    return cs.t("bus", date_key if date_key in DATES else "today", lang)


def type_key(bus: dict) -> str:
    return ("ac" if bus["ac"] else "nonac") + ("_sleeper" if bus["sleeper"] else "_seater")


def type_label(bus: dict, lang: str) -> str:
    return cs.t("bus", "line_type_" + type_key(bus), lang)


def hours_label(total_min: int, lang: str) -> str:
    h, m = advisor.hours_minutes(total_min)
    return cs.t("bus", "hours", lang, h=h) if not m else cs.t("bus", "hours_min", lang, h=h, m=m)


# ----------------------------------------------------------------------------------- lookup
def fetch(slots: dict, settings) -> sources.SourceResult:
    frm, to = slots.get("from"), slots.get("to")
    sample = [b for b in _db()["buses"]
              if (frm is None or b["from"] == frm) and (to is None or b["to"] == to)]
    res = sources.fetch(SERVICE_KEY, sample, settings,
                        params={"from": frm, "to": to, "date": slots.get("date")},
                        sample_note=_db()["notice"])
    items = list(res.items)
    # comfort preferences narrow the list, but never empty it: if nothing matches we show everything again
    for key, field in (("ac", "ac"), ("sleeper", "sleeper")):
        want = slots.get(key)
        if want is not None:
            narrowed = [b for b in items if bool(b[field]) == bool(want)]
            if narrowed:
                items = narrowed
    res.items = sorted(items, key=lambda b: b["depart"])
    return res


def has_route(frm: str, to: str) -> bool:
    return any(r["from"] == frm and r["to"] == to for r in routes())


# ----------------------------------------------------------------------------------- the advice rules
def value_score(bus: dict, fastest_min: int) -> float:
    """Lower is better: fare, plus ₹2 for every minute slower than the quickest bus, minus a rating bonus."""
    return (bus["fare"]
            + RUPEES_PER_EXTRA_MINUTE * max(0, bus["duration_min"] - fastest_min)
            - RATING_WEIGHT * (float(bus.get("rating") or 0) - 3.5))


def recommend(items: list, slots: dict, lang: str) -> advisor.Recommendation:
    if not items:
        return advisor.Recommendation()
    seats = int(slots.get("seats") or DEFAULT_SEATS)
    pool = [b for b in items if b["seats_available"] >= seats] or items

    fastest = advisor.best_by(pool, lambda b: b["duration_min"])
    cheapest = advisor.best_by(pool, lambda b: b["fare"])
    pick = advisor.best_by(pool, lambda b: (value_score(b, fastest["duration_min"]), b["fare"]))

    headline = cs.t("bus", "pick_bus", lang, op=cs.local(pick["operator"], lang), type=type_label(pick, lang),
                    dep=_clock(pick["depart"], lang), fare=pick["fare"])

    bits = []
    if pick["id"] == cheapest["id"]:
        bits.append(cs.t("bus", "why_cheap", lang, hrs=hours_label(pick["duration_min"], lang)))
    elif pick["id"] == fastest["id"]:
        bits.append(cs.t("bus", "why_fast", lang, hrs=hours_label(pick["duration_min"], lang)))
    elif fastest["fare"] > pick["fare"]:
        bits.append(cs.t("bus", "why_value", lang, diff=fastest["fare"] - pick["fare"],
                         late=pick["duration_min"] - fastest["duration_min"]))
    else:
        bits.append(cs.t("bus", "why_fast", lang, hrs=hours_label(pick["duration_min"], lang)))
    if float(pick.get("rating") or 0) >= 4.0:
        bits.append(cs.t("bus", "why_rating", lang, r=pick["rating"]).strip())
    if slots.get("ac") is not None or slots.get("sleeper") is not None:
        bits.append(cs.t("bus", "why_comfort", lang, type=type_label(pick, lang)).strip())

    return advisor.Recommendation(option=pick, headline=headline, reason=" ".join(bits),
                                  runner_up=fastest if fastest["id"] != pick["id"] else cheapest,
                                  metrics={"fare": pick["fare"], "duration_min": pick["duration_min"],
                                           "rating": pick["rating"], "total": pick["fare"] * seats})


def _clock(hhmm: str, lang: str) -> str:
    """'21:30' -> 'రాత్రి 9:30' / 'ರಾತ್ರಿ 9:30' / '9:30 PM'."""
    h, m = (hhmm or "0:00").split(":")
    hh, h12 = int(h), int(h) % 12 or 12
    if lang == "en":
        return f"{h12}:{m} {'AM' if hh < 12 else 'PM'}"
    part = ("morning" if hh < 12 else "afternoon" if hh < 16 else "evening" if hh < 21 else "night")
    return f"{cs.t('movie', 'when_' + part, lang)} {h12}:{m}"


# ----------------------------------------------------------------------------------- presentation
def lines(bus: dict, lang: str) -> list:
    return [
        cs.t("bus", "line_bus", lang, dep=_clock(bus["depart"], lang), arr=_clock(bus["arrive"], lang),
             hrs=hours_label(bus["duration_min"], lang), fare=bus["fare"]),
        cs.t("bus", "line_rating", lang, r=bus["rating"], n=bus["seats_available"]),
    ]


def card(bus: dict, lang: str) -> dict:
    return {
        "id": bus["id"],
        "service": SERVICE_KEY,
        "price": bus["fare"],
        "title": _clock(bus["depart"], lang),
        "subtitle": cs.local(bus["operator"], lang),
        "lines": [f"{type_label(bus, lang)} · ₹{bus['fare']}",
                  hours_label(bus["duration_min"], lang),
                  cs.t("bus", "line_rating", lang, r=bus["rating"], n=bus["seats_available"])],
        "meta": {"ac": bus["ac"], "sleeper": bus["sleeper"], "duration_min": bus["duration_min"],
                 "rating": bus["rating"], "seats_available": bus["seats_available"],
                 "depart": bus["depart"], "arrive": bus["arrive"]},
    }


def cards(items: list, lang: str) -> list:
    return [card(b, lang) for b in items]


def total_amount(bus: dict, slots: dict) -> int:
    return int(bus["fare"]) * int(slots.get("seats") or DEFAULT_SEATS)


def build_summary(bus: dict, slots: dict, mode: str, payee: Optional[dict] = None) -> dict:
    seats = int(slots.get("seats") or DEFAULT_SEATS)
    if mode == "upi_intent" and payee:
        disclosure = (f"You will pay {payee['name']} ({payee['vpa']}) inside your UPI app. "
                      "This demo cannot hold or issue a bus ticket, whatever the UPI app shows.")
    else:
        disclosure = "DEMO MODE - simulated payment. No money moves and NO seat is booked."
    return {
        "service": SERVICE_NAME,
        "service_key": SERVICE_KEY,
        "account_ref": bus["id"],
        "account_name": cs.local(bus["operator"], "en"),
        "plan_id": bus["id"],
        "plan_name": f"{cs.local(bus['operator'], 'en')}, {bus['depart']} departure",
        "amount": total_amount(bus, slots),
        "validity_days": 0,
        "mode": mode,
        "payee": payee,
        "disclosure": disclosure,
        "data_notice": "Sample/demo bus data - not live availability. No seat is reserved.",
        "details": [
            ("Route", f"{place_name(bus['from'], 'en')} to {place_name(bus['to'], 'en')}"),
            ("When", (slots.get("date") or "today").replace("_", " ")),
            ("Bus", f"{cs.local(bus['operator'], 'en')} ({type_key(bus).replace('_', ' ')})"),
            ("Departs", f"{bus['depart']} - arrives {bus['arrive']}"),
            ("Seats", f"{seats} x Rs {bus['fare']}"),
        ],
    }


def validate_selection(bus_id: str, slots: dict):
    errors = []
    bus = get_bus(bus_id)
    if bus is None:
        errors.append("Unknown bus.")
    seats = int(slots.get("seats") or DEFAULT_SEATS)
    if not 1 <= seats <= MAX_SEATS:
        errors.append("Seat count out of range.")
    elif bus and bus["seats_available"] < seats:
        errors.append("Not enough sample seats on that bus.")
    return (not errors, errors, bus)
