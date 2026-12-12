"""One slot-filling flow per service, in the shape the conversation state machine expects.

A flow declares:
  required   - the slots that must be filled before we can show options, in the order we ask for them
  ask/chips  - the one short question for a missing slot, and the tappable chips that answer it
  extract    - everything the sentence tells us about this service (the user may answer three things at once)
  options    - look the options up (live or sample) and recommend one, both from backend data
  pitch      - the shopkeeper sentence: what's on offer, what I'd take, and why - with the numbers in it
  summary    - the readback / payment summary

The conversation module drives all of this; nothing here talks to payments, and no LLM is involved.
DTH keeps its own hand-written flow in conversation.py (it predates this engine and its wording is the reference).
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

from ..services import bus_booking as bus
from ..services import mobile_recharge as mob
from ..services import movie_booking as mov
from . import copy_services as cs
from . import slots as sl

DEFAULTS = {
    "mobile": {"circle": "ap-ts"},
    "movie": {"tickets": mov.DEFAULT_TICKETS},
    "bus": {"seats": bus.DEFAULT_SEATS},
}
REGION_CIRCLE = {"telugu": "ap-ts", "kannada": "karnataka"}


@dataclass
class Flow:
    key: str
    required: list
    ask: dict
    chips: dict
    extract: Callable
    fetch: Callable
    recommend: Callable
    cards: Callable
    lead: Callable
    selected_text: Callable
    readback_what: Callable
    total_amount: Callable
    build_summary: Callable
    validate: Callable
    match: Callable
    chip_labels: dict = field(default_factory=dict)


# ===================================================================================== mobile recharge
def _mobile_extract(text: str, slots: dict, lang: str) -> dict:
    out = {}
    num = sl.phone(text)
    if num:
        out["phone"] = num
    elif sl.wants_demo(text) and not slots.get("phone"):
        out["phone"] = mob.DEMO_NUMBER
    op = sl.operator(text)
    if op:
        out["operator"] = op
    use = sl.usage(text)
    if use:
        out["usage"] = use
    dur = sl.duration(text)
    if dur:
        out["duration"] = dur
    return out


def _mobile_match(items: list, text: str, intent, slots: dict):
    if intent.amount is not None:
        return next((p for p in items if p["price"] == intent.amount), None)
    if intent.ordinal and 1 <= intent.ordinal <= len(items):
        return items[intent.ordinal - 1]
    return None


MOBILE = Flow(
    key="mobile",
    required=["phone", "operator", "usage", "duration"],
    ask={
        "phone": lambda s, lang, st: cs.t("mobile", "ask_phone", lang),
        "operator": lambda s, lang, st: cs.t("mobile", "ask_operator", lang),
        "usage": lambda s, lang, st: cs.t("mobile", "ask_usage", lang),
        "duration": lambda s, lang, st: cs.t("mobile", "ask_duration", lang),
    },
    chips={
        "phone": lambda s, lang, st: [cs.t("mobile", "demo_number", lang)],
        "operator": lambda s, lang, st: [mob.operator_name(o, lang) for o in mob.operator_ids()],
        "usage": lambda s, lang, st: [cs.t("mobile", "usage_data", lang), cs.t("mobile", "usage_calls", lang),
                                      cs.t("mobile", "usage_ott", lang)],
        "duration": lambda s, lang, st: [cs.t("mobile", "dur_short", lang), cs.t("mobile", "dur_medium", lang),
                                         cs.t("mobile", "dur_year", lang)],
    },
    extract=_mobile_extract,
    fetch=lambda s, st: mob.fetch(s, st),
    recommend=lambda items, s, lang: mob.recommend(items, s, lang),
    cards=lambda items, lang: mob.cards(items, lang),
    lead=lambda s, lang: cs.t("mobile", "pitch_lead", lang, op=mob.operator_name(s.get("operator"), lang)),
    selected_text=lambda opt, s, lang: cs.t(
        "mobile", "selected", lang, op=mob.operator_name(opt["operator"], lang), amt=opt["price"],
        line=mob.summary_line(opt, lang), cpd=cs.t("mobile", "line_cpd", lang,
                                                   c=mob.metrics(opt)["cost_per_day"])),
    readback_what=lambda opt, s, lang: cs.t(
        "mobile", "readback_what", lang, op=mob.operator_name(opt["operator"], lang),
        num=s.get("phone") or mob.DEMO_NUMBER, line=mob.summary_line(opt, lang)),
    total_amount=lambda opt, s: opt["price"],
    build_summary=lambda opt, s, mode, payee: mob.build_summary(opt, s, mode, payee),
    validate=lambda opt_id, s: mob.validate_selection(opt_id, s),
    match=_mobile_match,
)


# ===================================================================================== movie booking
def _movie_extract(text: str, slots: dict, lang: str) -> dict:
    out = {}
    c = sl.city(text)
    if c:
        out["city"] = c
    m = sl.movie(text, c or slots.get("city"))
    if m:
        out["movie"] = m
        if not slots.get("city") and not c:
            # they named a film before a city: if it plays in only one city, that settles it
            cities = (mov.movie(m) or {}).get("cities", [])
            if len(cities) == 1:
                out["city"] = cities[0]
    w = sl.when(text)
    if w:
        out["when"] = w
    n = sl.count(text, mov.MAX_TICKETS)
    if n:
        out["tickets"] = n
    d = sl.date_key(text)
    if d:
        out["date"] = d
    return out


def _movie_match(items: list, text: str, intent, slots: dict):
    if intent.ordinal and 1 <= intent.ordinal <= len(items):
        return items[intent.ordinal - 1]
    if intent.amount is not None:
        hit = next((s for s in items if s["price"] == intent.amount), None)
        if hit:
            return hit
    low = sl.norm(text)
    for s in items:  # "7:30" or "19:30"
        hh, mm = s["time"].split(":")
        if f"{int(hh) % 12 or 12}:{mm}" in low or s["time"] in low:
            return s
    for s in items:  # "IMAX", "4DX"
        if s["format"].lower() in low:
            return s
    return None


MOVIE = Flow(
    key="movie",
    required=["city", "movie", "when"],
    ask={
        "city": lambda s, lang, st: cs.t("movie", "ask_city", lang),
        "movie": lambda s, lang, st: cs.t("movie", "ask_movie", lang, city=mov.city_name(s.get("city"), lang)),
        "when": lambda s, lang, st: cs.t("movie", "ask_when", lang),
    },
    chips={
        "city": lambda s, lang, st: [cs.local(c["name"], lang) for c in mov.cities_for_region(s.get("region"))][:4],
        "movie": lambda s, lang, st: [cs.local(m["title"], lang) for m in mov.movies(s.get("city"))][:5],
        "when": lambda s, lang, st: [cs.t("movie", "when_" + w, lang) for w in mov.available_windows(s, st)],
    },
    extract=_movie_extract,
    fetch=lambda s, st: mov.fetch(s, st),
    recommend=lambda items, s, lang: mov.recommend(items, s, lang),
    cards=lambda items, lang: mov.cards(items, lang),
    lead=lambda s, lang: cs.t("movie", "pitch_lead", lang, movie=mov.movie_title(s.get("movie"), lang),
                              city=mov.city_name(s.get("city"), lang)),
    selected_text=lambda opt, s, lang: cs.t(
        "movie", "selected", lang, movie=mov.movie_title(opt["movie"], lang),
        time=mov.time_label(opt["time"], lang), theatre=cs.local(opt["theatre"], lang), fmt=opt["format"],
        tickets=s.get("tickets") or mov.DEFAULT_TICKETS, amt=mov.total_amount(opt, s)),
    readback_what=lambda opt, s, lang: cs.t(
        "movie", "readback_what", lang, movie=mov.movie_title(opt["movie"], lang),
        time=mov.time_label(opt["time"], lang), theatre=cs.local(opt["theatre"], lang), fmt=opt["format"],
        tickets=s.get("tickets") or mov.DEFAULT_TICKETS),
    total_amount=lambda opt, s: mov.total_amount(opt, s),
    build_summary=lambda opt, s, mode, payee: mov.build_summary(opt, s, mode, payee),
    validate=lambda opt_id, s: mov.validate_selection(opt_id, s),
    match=_movie_match,
)


# ===================================================================================== bus booking
def _bus_extract(text: str, slots: dict, lang: str) -> dict:
    out = {}
    found = sl.places(text)
    low = sl.norm(text)
    if found:
        # "Hyderabad nunchi Bengaluru ki" - the first named place is the origin
        if len(found) >= 2:
            out["from"], out["to"] = found[0], found[1]
        elif not slots.get("from"):
            out["from"] = found[0]
        elif found[0] != slots.get("from"):
            out["to"] = found[0]
        elif any(w in low for w in ("to ", "ki ", "కి", "వరకు", "ಗೆ", "ವರೆಗೆ")):
            out["to"] = found[0]
    d = sl.date_key(text)
    if d:
        out["date"] = d
    a, s_pref = sl.ac(text), sl.sleeper(text)
    if a is not None:
        out["ac"] = a
    if s_pref is not None:
        out["sleeper"] = s_pref
    n = sl.count(text, bus.MAX_SEATS)
    if n:
        out["seats"] = n
    return out


def _bus_match(items: list, text: str, intent, slots: dict):
    if intent.ordinal and 1 <= intent.ordinal <= len(items):
        return items[intent.ordinal - 1]
    if intent.amount is not None:
        hit = next((b for b in items if b["fare"] == intent.amount), None)
        if hit:
            return hit
    low = sl.norm(text)
    for b in items:
        name = sl.norm(cs.local(b["operator"], "en")).split()[0]
        if len(name) >= 3 and name in low:
            return b
    for b in items:
        hh, mm = b["depart"].split(":")
        if f"{int(hh) % 12 or 12}:{mm}" in low or b["depart"] in low:
            return b
    return None


BUS = Flow(
    key="bus",
    required=["from", "to", "date", "comfort"],
    ask={
        "from": lambda s, lang, st: cs.t("bus", "ask_from", lang),
        "to": lambda s, lang, st: cs.t("bus", "ask_to", lang, frm=bus.place_name(s.get("from"), lang)),
        "date": lambda s, lang, st: cs.t("bus", "ask_date", lang),
        "comfort": lambda s, lang, st: cs.t("bus", "ask_comfort", lang),
    },
    chips={
        "from": lambda s, lang, st: [bus.place_name(p, lang) for p in bus.origins()][:5],
        "to": lambda s, lang, st: [bus.place_name(p, lang) for p in bus.destinations(s.get("from"))][:5],
        "date": lambda s, lang, st: [cs.t("bus", k, lang) for k in ("today", "tomorrow", "day_after")],
        "comfort": lambda s, lang, st: [cs.t("bus", "pref_ac", lang), cs.t("bus", "pref_nonac", lang),
                                        cs.t("bus", "pref_sleeper", lang), cs.t("bus", "pref_any", lang)],
    },
    extract=_bus_extract,
    fetch=lambda s, st: bus.fetch(s, st),
    recommend=lambda items, s, lang: bus.recommend(items, s, lang),
    cards=lambda items, lang: bus.cards(items, lang),
    lead=lambda s, lang: cs.t("bus", "pitch_lead", lang, frm=bus.place_name(s.get("from"), lang),
                              to=bus.place_name(s.get("to"), lang),
                              date=bus.date_label(s.get("date"), lang)),
    selected_text=lambda opt, s, lang: cs.t(
        "bus", "selected", lang, op=cs.local(opt["operator"], lang), type=bus.type_label(opt, lang),
        dep=bus._clock(opt["depart"], lang), seats=s.get("seats") or bus.DEFAULT_SEATS,
        amt=bus.total_amount(opt, s)),
    readback_what=lambda opt, s, lang: cs.t(
        "bus", "readback_what", lang, frm=bus.place_name(opt["from"], lang), to=bus.place_name(opt["to"], lang),
        date=bus.date_label(s.get("date"), lang), op=cs.local(opt["operator"], lang),
        type=bus.type_label(opt, lang), dep=bus._clock(opt["depart"], lang),
        seats=s.get("seats") or bus.DEFAULT_SEATS),
    total_amount=lambda opt, s: bus.total_amount(opt, s),
    build_summary=lambda opt, s, mode, payee: bus.build_summary(opt, s, mode, payee),
    validate=lambda opt_id, s: bus.validate_selection(opt_id, s),
    match=_bus_match,
)
FLOWS = {"mobile": MOBILE, "movie": MOVIE, "bus": BUS}


def get(service_key: str) -> Optional[Flow]:
    return FLOWS.get(service_key)


def defaults_for(service_key: str, region: str) -> dict:
    base = dict(DEFAULTS.get(service_key, {}))
    if service_key == "mobile":
        base["circle"] = REGION_CIRCLE.get(region, "ap-ts")
    if service_key == "movie":
        base["region"] = region
    return base


def extract(flow: Flow, text: str, slots: dict, lang: str, asking: Optional[str] = None) -> dict:
    """What this sentence tells us. `asking` is the slot we just asked about, so that an answer like
    'anything is fine' still counts as an answer to that question."""
    out = flow.extract(text, slots, lang)
    others = set(out) - {"comfort", "when"}
    if flow.key == "bus" and asking == "comfort":
        # an answer counts if it named a preference, or if it named nothing at all ("anything is fine");
        # if it answered some *other* detail instead, the comfort question still stands
        if ("ac" in out or "sleeper" in out) or not others:
            out["comfort"] = True
    if flow.key == "movie" and asking == "when" and not out.get("when") and not others:
        # "any time is fine" - show the whole day rather than dead-ending on the question
        out["when"] = "any"
    return out


def missing(flow: Flow, slots: dict) -> Optional[str]:
    for name in flow.required:
        v = slots.get(name)
        if v is None or v == "":
            return name
    return None
