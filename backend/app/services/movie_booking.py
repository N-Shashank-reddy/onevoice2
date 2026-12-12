"""Movie showtimes (SAMPLE data, demo only).

Honest by design: no seat is ever held and no booking is made. The flow ends either in a clearly-labelled demo
payment or in a handoff the user is told about. Prices, showtimes and seat counts come from movies.json and the
recommendation is computed from them.
"""
from typing import Optional

from ..agent import copy_services as cs
from . import advisor
from . import sources

SERVICE_KEY = "movie"
SERVICE_NAME = "Movie ticket (demo)"
DATA_FILE = "movies.json"
DEFAULT_TICKETS = 2
MAX_TICKETS = 10

WINDOWS = {"morning": (0, 719), "afternoon": (720, 1019), "evening": (1020, 1259), "night": (1260, 1439)}
PREMIUM_FORMATS = {"IMAX", "4DX", "3D"}


def _db() -> dict:
    return sources.load_json(DATA_FILE)


def cities() -> list:
    return _db()["cities"]


def city(city_id: str) -> Optional[dict]:
    return next((c for c in cities() if c["id"] == city_id), None)


def city_name(city_id: str, lang: str) -> str:
    c = city(city_id)
    return cs.local(c["name"], lang) if c else (city_id or "")


def cities_for_region(region: str) -> list:
    """Telugu speakers see Telugu-belt cities first, but every city stays reachable."""
    ordered = sorted(cities(), key=lambda c: 0 if c.get("region") == region else 1)
    return ordered


def movies(city_id: Optional[str] = None) -> list:
    return [m for m in _db()["movies"] if city_id is None or city_id in m["cities"]]


def movie(movie_id: str) -> Optional[dict]:
    return next((m for m in _db()["movies"] if m["id"] == movie_id), None)


def movie_title(movie_id: str, lang: str) -> str:
    m = movie(movie_id)
    return cs.local(m["title"], lang) if m else (movie_id or "")


def get_show(show_id: str) -> Optional[dict]:
    return next((s for s in _db()["shows"] if s["id"] == show_id), None)


# ----------------------------------------------------------------------------------- time helpers
def minutes(hhmm: str) -> int:
    h, m = (hhmm or "0:00").split(":")
    return int(h) * 60 + int(m)


def window_of(hhmm: str) -> str:
    mins = minutes(hhmm)
    for name, (lo, hi) in WINDOWS.items():
        if lo <= mins <= hi:
            return name
    return "night"


def time_label(hhmm: str, lang: str) -> str:
    """'19:30' -> 'సాయంత్రం 7:30' / 'ಸಂಜೆ 7:30' / '7:30 PM' - the part-of-day word comes first in Telugu/Kannada."""
    h, m = (hhmm or "0:00").split(":")
    h12 = int(h) % 12 or 12
    part = cs.t("movie", "when_" + window_of(hhmm), lang)
    clock = f"{h12}:{m}"
    if lang == "en":
        return f"{clock} {'AM' if int(h) < 12 else 'PM'}"
    return f"{part} {clock}"


def window_label(window: str, lang: str) -> str:
    key = "when_" + (window or "any")
    return cs.t("movie", key if key in cs.MOVIE else "when_any", lang)


# ----------------------------------------------------------------------------------- lookup
def fetch(slots: dict, settings) -> sources.SourceResult:
    city_id, movie_id = slots.get("city"), slots.get("movie")
    sample = [s for s in _db()["shows"]
              if (city_id is None or s["city"] == city_id) and (movie_id is None or s["movie"] == movie_id)]
    res = sources.fetch(SERVICE_KEY, sample, settings,
                        params={"city": city_id, "movie": movie_id, "date": slots.get("date")},
                        sample_note=_db()["notice"])
    items = list(res.items)
    want = slots.get("when")
    if want and want != "any":
        narrowed = [s for s in items if window_of(s["time"]) == want]
        if narrowed:
            items = narrowed
    res.items = sorted(items, key=lambda s: minutes(s["time"]))
    return res


def shows_in_window(slots: dict, settings, window: str) -> list:
    return [s for s in fetch({**slots, "when": None}, settings).items if window_of(s["time"]) == window]


def available_windows(slots: dict, settings) -> list:
    seen = []
    for s in fetch({**slots, "when": None}, settings).items:
        w = window_of(s["time"])
        if w not in seen:
            seen.append(w)
    return seen


# ----------------------------------------------------------------------------------- the advice rules
def recommend(items: list, slots: dict, lang: str) -> advisor.Recommendation:
    """Fits the asked-for time window, has room for the whole group, and costs the least for that."""
    if not items:
        return advisor.Recommendation()
    tickets = int(slots.get("tickets") or DEFAULT_TICKETS)
    roomy = [s for s in items if s["seats_available"] >= tickets] or items
    standard = [s for s in roomy if s["format"] not in PREMIUM_FORMATS]
    pool = standard or roomy
    pick = advisor.best_by(pool, lambda s: (s["price"], -s["seats_available"]))

    headline = cs.t("movie", "pick_show", lang, time=time_label(pick["time"], lang),
                    theatre=cs.local(pick["theatre"], lang), fmt=pick["format"], price=pick["price"])

    bits = []
    if slots.get("when"):
        bits.append(cs.t("movie", "why_time", lang, when=window_label(slots["when"], lang)))
    rival = advisor.runner_up(pool, pick, lambda s: (s["price"], -s["seats_available"]))
    if rival and rival["price"] > pick["price"]:
        bits.append(cs.t("movie", "why_price", lang, diff=rival["price"] - pick["price"]))
    bits.append(cs.t("movie", "why_seats", lang, n=pick["seats_available"]))
    premium = advisor.best_by([s for s in items if s["format"] in PREMIUM_FORMATS], lambda s: s["price"])
    if premium and premium["price"] > pick["price"]:
        bits.append(cs.t("movie", "why_format", lang, fmt=premium["format"], imax=premium["price"],
                         diff=premium["price"] - pick["price"]).strip())

    return advisor.Recommendation(option=pick, headline=headline, reason=" ".join(bits), runner_up=rival,
                                  metrics={"price": pick["price"], "seats_available": pick["seats_available"],
                                           "total": pick["price"] * tickets})


# ----------------------------------------------------------------------------------- presentation
def lines(show: dict, lang: str) -> list:
    return [
        cs.t("movie", "line_show", lang, time=time_label(show["time"], lang),
             theatre=cs.local(show["theatre"], lang), fmt=show["format"], price=show["price"]),
        cs.t("movie", "line_seats", lang, n=show["seats_available"]),
    ]


def card(show: dict, lang: str) -> dict:
    return {
        "id": show["id"],
        "service": SERVICE_KEY,
        "price": show["price"],
        "title": time_label(show["time"], lang),
        "subtitle": cs.local(show["theatre"], lang),
        "lines": [f"{show['format']} · ₹{show['price']}", cs.t("movie", "line_seats", lang, n=show["seats_available"])],
        "meta": {"format": show["format"], "seats_available": show["seats_available"],
                 "window": window_of(show["time"]), "movie": show["movie"], "time": show["time"]},
    }


def cards(items: list, lang: str) -> list:
    return [card(s, lang) for s in items]


def total_amount(show: dict, slots: dict) -> int:
    return int(show["price"]) * int(slots.get("tickets") or DEFAULT_TICKETS)


def build_summary(show: dict, slots: dict, mode: str, payee: Optional[dict] = None) -> dict:
    tickets = int(slots.get("tickets") or DEFAULT_TICKETS)
    m = movie(show["movie"]) or {}
    title = cs.local(m.get("title", {}), "en")
    if mode == "upi_intent" and payee:
        disclosure = (f"You will pay {payee['name']} ({payee['vpa']}) inside your UPI app. "
                      "This demo cannot hold or issue a cinema ticket, whatever the UPI app shows.")
    else:
        disclosure = "DEMO MODE - simulated payment. No money moves and NO seat is booked."
    return {
        "service": SERVICE_NAME,
        "service_key": SERVICE_KEY,
        "account_ref": show["id"],
        "account_name": title,
        "plan_id": show["id"],
        "plan_name": f"{title}, {show['time']}, {show['format']}",
        "amount": total_amount(show, slots),
        "validity_days": 0,
        "mode": mode,
        "payee": payee,
        "disclosure": disclosure,
        "data_notice": "Sample/demo showtimes and prices - not live cinema listings. No seat is reserved.",
        "details": [
            ("Film", title),
            ("Cinema", cs.local(show["theatre"], "en")),
            ("Show", f"{show['time']} ({show['format']})"),
            ("Tickets", f"{tickets} x Rs {show['price']}"),
        ],
    }


def validate_selection(show_id: str, slots: dict):
    errors = []
    show = get_show(show_id)
    if show is None:
        errors.append("Unknown show.")
    tickets = int(slots.get("tickets") or DEFAULT_TICKETS)
    if not 1 <= tickets <= MAX_TICKETS:
        errors.append("Ticket count out of range.")
    elif show and show["seats_available"] < tickets:
        errors.append("Not enough sample seats on that show.")
    return (not errors, errors, show)
