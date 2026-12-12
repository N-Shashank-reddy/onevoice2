"""Backend-controlled conversation state machine, now for four services.

The intent provider only *interprets* text. Every transition, every lookup and every amount is decided here,
against the backend's own data. Nothing in this module calls payment or booking execution (see api/payments.py),
and nothing here lets a model choose an option: recommendations come from the services' own rule code.

Shape of a turn:
    language -> service -> details (one question at a time) -> options + advice -> confirm -> payment button

DTH keeps its original hand-written flow (its wording is the reference tone for the others); mobile, movie and
bus run through the generic slot-filling engine in flows.py.
"""
import uuid
from dataclasses import dataclass, field
from typing import Optional

from ..config import Settings
from ..models.schemas import LANGS, REGION_OF
from ..payments.upi import effective_mode
from ..services import advisor, bus_booking, catalog, mobile_recharge, movie_booking
from ..services import dth_recharge as dth
from ..services import pitch, router
from . import copy, flows
from . import copy_services as cs
from . import slots as sl
from .intent import Intent, get_intent_provider
from .numbers import speechify

TERMINAL = {"DEMO_COMPLETE", "PAYMENT_PENDING", "PAYMENT_VERIFIED", "PAYMENT_NOT_VERIFIED", "RECHARGE_PENDING"}
READY = {"DEMO_PAYMENT", "PAYMENT_HANDOFF"}
CHOOSING = {"IDLE", "CHOOSING_SERVICE"}
# generic states; DTH additionally uses IDENTIFYING_INTENT / COLLECTING_SUBSCRIBER / SHOWING_PLANS / PLAN_SELECTED
OPTION_STATES = {"SHOWING_OPTIONS", "OPTION_SELECTED", "SHOWING_PLANS", "PLAN_SELECTED"}

OPTION_LOOKUP = {
    "dth": lambda oid: dth.get_plan(oid),
    "mobile": lambda oid: mobile_recharge.get_plan(oid),
    "movie": lambda oid: movie_booking.get_show(oid),
    "bus": lambda oid: bus_booking.get_bus(oid),
}


@dataclass
class Session:
    id: str
    state: str = "IDLE"
    language: str = "te-en"
    region: str = "telugu"            # which regional pack/city family we are shopping in (follows the language)
    service: Optional[str] = None     # dth | mobile | movie | bus
    slots: dict = field(default_factory=dict)
    asking: Optional[str] = None      # the slot we just asked a question about
    selected_id: Optional[str] = None
    recommended_id: Optional[str] = None
    last_options: list = field(default_factory=list)
    last_source: Optional[object] = None
    confirmed: bool = False
    transaction_id: Optional[str] = None
    # --- DTH-specific (unchanged from v0.2.x) ---
    provider: Optional[str] = None
    subscriber: Optional[dict] = None
    amount_hint: Optional[int] = None
    selected_plan_id: Optional[str] = None
    pref_months: Optional[int] = None
    pref_hd: Optional[bool] = None

    def reset(self):
        """Back to the service chooser."""
        self.state, self.service, self.asking = "IDLE", None, None
        self.slots = {}
        self.selected_id = self.recommended_id = None
        self.last_options, self.last_source = [], None
        self.confirmed, self.transaction_id = False, None
        self.provider = self.subscriber = None
        self.amount_hint = self.selected_plan_id = None
        self.pref_months = self.pref_hd = None

    def start_service(self, key: str):
        prev_region = self.region
        self.reset()
        self.region = prev_region
        self.service = key
        self.slots = flows.defaults_for(key, self.region)
        if key == "dth":
            self.state, self.provider = "COLLECTING_SUBSCRIBER", dth.SUPPORTED_PROVIDER
            self.slots["region"] = self.region
        else:
            self.state = "COLLECTING"


SESSIONS: dict = {}
_MAX_SESSIONS = 500


def get_session(session_id: Optional[str], lang: str = "te-en") -> Session:
    if session_id and session_id in SESSIONS:
        return SESSIONS[session_id]
    if len(SESSIONS) >= _MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS)))
    s = Session(id=uuid.uuid4().hex, language=lang)
    SESSIONS[s.id] = s
    return s


def _t(key: str, lang: str, **kw) -> str:
    return copy.t(key, lang, **kw)


def _payee(settings: Settings, mode: str):
    return {"name": settings.upi_merchant_name, "vpa": settings.upi_merchant_vpa} if mode == "upi_intent" else None


def _mode_line(mode: str, lang: str, settings: Settings) -> str:
    return _t("mode_demo", lang) if mode == "demo" else _t("mode_upi", lang, payee=settings.upi_merchant_name)


# ===================================================================================== response assembly
def _step(s: Session) -> int:
    if not s.service:
        return 0
    if s.state in TERMINAL or s.state in READY:
        return 4
    if s.state == "AWAITING_CONFIRMATION":
        return 3
    if s.state in OPTION_STATES:
        return 2
    return 1


def _selected_option(s: Session):
    if s.service == "dth":
        return dth.get_plan(s.selected_plan_id) if s.selected_plan_id else None
    if s.service and s.selected_id:
        return OPTION_LOOKUP[s.service](s.selected_id)
    return None


def _summary(s: Session, mode: str, payee) -> Optional[dict]:
    opt = _selected_option(s)
    if not opt:
        return None
    if s.service == "dth":
        return dth.build_summary(opt, s.subscriber, mode, payee) if s.subscriber else None
    return flows.get(s.service).build_summary(opt, s.slots, mode, payee)


def _slot_chips(s: Session) -> list:
    """The details the user has already given, for the live chips at the top of the screen."""
    lang, out = s.language, []

    def add(label_tuple, value):
        if value not in (None, "", []):
            out.append({"label": label_tuple[copy.idx(lang)], "value": str(value)})

    if s.service == "dth":
        add(("ఖాతా", "ಖಾತೆ", "Account"), s.subscriber["ref"] if s.subscriber else None)
        add(("ప్యాక్", "ಪ್ಯಾಕ್", "Pack"), ("HD" if s.slots.get("hd") else None))
    elif s.service == "mobile":
        add(("నంబర్", "ನಂಬರ್", "Number"), s.slots.get("phone"))
        add(("నెట్‌వర్క్", "ನೆಟ್‌ವರ್ಕ್", "Network"),
            mobile_recharge.operator_name(s.slots["operator"], lang) if s.slots.get("operator") else None)
        use = s.slots.get("usage")
        add(("వాడకం", "ಬಳಕೆ", "Use"), cs.t("mobile", "usage_" + use, lang) if use else None)
        dur = s.slots.get("duration")
        add(("కాలం", "ಅವಧಿ", "For"), cs.t("mobile", "dur_" + dur, lang) if dur else None)
    elif s.service == "movie":
        add(("ఊరు", "ಊರು", "City"),
            movie_booking.city_name(s.slots["city"], lang) if s.slots.get("city") else None)
        add(("సినిమా", "ಸಿನಿಮಾ", "Film"),
            movie_booking.movie_title(s.slots["movie"], lang) if s.slots.get("movie") else None)
        w = s.slots.get("when")
        add(("టైం", "ಸಮಯ", "Time"), movie_booking.window_label(w, lang) if w else None)
        add(("టికెట్లు", "ಟಿಕೆಟ್", "Tickets"), s.slots.get("tickets"))
    elif s.service == "bus":
        add(("నుంచి", "ಇಂದ", "From"),
            bus_booking.place_name(s.slots["from"], lang) if s.slots.get("from") else None)
        add(("వరకు", "ಗೆ", "To"), bus_booking.place_name(s.slots["to"], lang) if s.slots.get("to") else None)
        add(("ఎప్పుడు", "ಯಾವಾಗ", "When"),
            bus_booking.date_label(s.slots["date"], lang) if s.slots.get("date") else None)
        if s.slots.get("ac") is not None:
            add(("బస్", "ಬಸ್", "Bus"), cs.t("bus", "pref_ac" if s.slots["ac"] else "pref_nonac", lang))
        if s.slots.get("sleeper") is not None:
            add(("సీటు", "ಸೀಟು", "Seat"), cs.t("bus", "pref_sleeper" if s.slots["sleeper"] else "pref_seater", lang))
        add(("సీట్లు", "ಸೀಟುಗಳು", "Seats"), s.slots.get("seats"))
    return out


def _suggestions(s: Session) -> list:
    lang = s.language
    if not s.service:
        return [catalog.name(k, copy.idx(lang)) for k in catalog.SERVICE_KEYS]
    if s.state in TERMINAL:
        return [catalog.name(k, copy.idx(lang)) for k in catalog.SERVICE_KEYS]
    if s.service == "dth":
        chip_plans = dth.list_plans(region=s.region) if s.state in {"SHOWING_PLANS", "AWAITING_CONFIRMATION"} else []
        base = copy.suggestions(s.state, lang, chip_plans)
        if s.state == "SHOWING_PLANS":
            base = [cs.t("common", "take_best", lang), cs.t("common", "which_better", lang)] + base
        return base
    flow = flows.get(s.service)
    if s.state == "COLLECTING" and s.asking and s.asking in flow.chips:
        try:
            return [c for c in flow.chips[s.asking](s.slots, lang, None) if c][:5]
        except Exception:
            return []
    if s.state == "SHOWING_OPTIONS":
        chips = [cs.t("common", "take_best", lang), cs.t("common", "which_better", lang)]
        for opt in s.last_options[:2]:
            price = opt.get("price") or opt.get("fare") or opt.get("amount")
            if price and f"₹{price}" not in chips:
                chips.append(f"₹{price}")
        return chips
    if s.state == "OPTION_SELECTED":
        return list(copy._STATIC_SUGGEST["PLAN_SELECTED"][copy.idx(lang)])
    if s.state == "AWAITING_CONFIRMATION":
        return [("అవును", "ಹೌದು", "Yes")[copy.idx(lang)], cs.t("common", "which_better", lang)]
    return []


def _cards(s: Session) -> list:
    if not s.service or not s.last_options:
        return []
    if s.service == "dth":
        return dth.cards(s.last_options, s.language)
    return flows.get(s.service).cards(s.last_options, s.language)


def _recommend_reason(s: Session) -> str:
    return s.slots.get("_reason", "")


def _resp(s: Session, reply: str, settings: Settings, engine="rules", notices=None):
    mode, reason = effective_mode(settings)
    summary = _summary(s, mode, _payee(settings, mode)) if (
        s.state == "AWAITING_CONFIRMATION" or s.state in READY or s.state in TERMINAL) else None
    notes = list(notices or [])
    if reason:
        notes.append(reason)
    src = s.last_source
    if src is not None and getattr(src, "live_error", None):
        notes.append(src.live_error)

    # DTH keeps its original `plans` field so existing clients and tests keep working
    dth_plans = []
    if s.service == "dth" and s.state in {"SHOWING_PLANS", "PLAN_SELECTED"}:
        dth_plans = dth.list_plans(region=s.region)

    return {
        "session_id": s.id, "state": s.state, "reply": reply,
        # `reply` is what is shown (digits); `speech` is what the TTS voice is given (amounts as native-script words)
        "speech": speechify(reply, s.language),
        "language": s.language, "region": s.region,
        "service": s.service,
        "services": catalog.cards(copy.idx(s.language)) if not s.service else [],
        "steps": catalog.steps(copy.idx(s.language)),
        "step": _step(s),
        "details": _slot_chips(s),
        "options": _cards(s),
        "recommended_id": s.recommended_id,
        "recommend_reason": _recommend_reason(s),
        "data_source": src.public() if src is not None else None,
        "plans": dth.public_plans(dth_plans), "selected_plan_id": s.selected_plan_id,
        "selected_id": s.selected_id or s.selected_plan_id,
        "summary": summary,
        "confirmed": s.confirmed, "payment_mode": mode, "engine": engine, "notices": notes,
        "suggestions": _suggestions(s),
    }


# ===================================================================================== service chooser
def _service_cards_reply(s: Session, key: str, settings: Settings, engine: str, **kw):
    return _resp(s, cs.t("common", key, s.language, **kw), settings, engine)


def _start(s: Session, service_key: str, settings: Settings, it: Intent, text: str):
    s.start_service(service_key)
    if service_key == "dth":
        if it.amount is not None:
            s.amount_hint = it.amount
        return _dth_collect(s, it, settings)
    # soak up anything useful the opening sentence already contained ("Hyderabad lo Pushpa evening")
    flow = flows.get(service_key)
    s.slots.update(flows.extract(flow, text, s.slots, s.language))
    return _generic_advance(s, it, text, settings, lead=cs.t("common", "switched", s.language,
                                                             svc=catalog.name(service_key, copy.idx(s.language))))


# ===================================================================================== DTH flow (v0.2.x)
def _dth_plans_msg(s: Session, lead_key: Optional[str], settings: Settings, **kw) -> str:
    """Optional lead sentence + the shopkeeper pitch, now with an explicit 'I suggest ...'."""
    res = dth.fetch({**s.slots, "region": s.region, "hd": None, "months": None}, settings)
    s.last_options, s.last_source = res.items, res
    rec = dth.recommend(res.items, {"hd": s.pref_hd}, s.language)
    s.recommended_id = rec.option_id
    s.slots["_reason"] = rec.reason
    lead = _t(lead_key, s.language, **kw) if lead_key else ""
    advice = rec.text(cs.t("common", "suggest_lead", s.language))
    return (lead + "\n" if lead else "") + pitch.plans_pitch(res.items, s.language, advice=advice)


def _dth_select(s: Session, plan: dict, settings: Settings, engine):
    s.selected_plan_id, s.selected_id = plan["id"], plan["id"]
    s.state, s.confirmed = "PLAN_SELECTED", False
    s.pref_months = s.pref_hd = None
    return _resp(s, pitch.selected_pitch(plan, s.language), settings, engine)


def _dth_after_subscriber(s: Session, settings: Settings, engine):
    hint, s.amount_hint = s.amount_hint, None
    if hint is not None:
        plan = dth.find_plan_by_amount(hint, region=s.region)
        if plan:
            return _dth_select(s, plan, settings, engine)
    s.state = "SHOWING_PLANS"
    if hint is not None:  # amount was spoken but matches no plan
        plans = dth.list_plans(region=s.region)
        return _resp(s, _t("no_plan", s.language, amt=hint, read=pitch.amounts_read(plans)), settings, engine)
    return _resp(s, _dth_plans_msg(s, "plans_intro", settings, ref=s.subscriber["ref"]), settings, engine)


def _dth_collect(s: Session, it: Intent, settings: Settings):
    if it.amount is not None and s.amount_hint is None:
        s.amount_hint = it.amount
    if it.subscriber_ref:  # an explicit ID always wins over the word "demo" inside it
        sub = dth.get_subscriber(it.subscriber_ref)
        if not sub:
            return _resp(s, _t("sub_missing", s.language, ref=it.subscriber_ref), settings, it.engine)
        s.subscriber = sub
    elif it.use_demo:
        s.subscriber = dth.default_demo_subscriber()
    else:
        s.state = "COLLECTING_SUBSCRIBER"
        return _resp(s, _t("ask_sub", s.language), settings, it.engine)
    return _dth_after_subscriber(s, settings, it.engine)


@dataclass
class Pick:
    plan: Optional[dict] = None
    missing: Optional[int] = None   # an amount was asked for that no plan has
    ask: Optional[tuple] = None     # (copy key, kwargs): a follow-up question to narrow the choice


def _pick_plan(it: Intent, region: str) -> Pick:
    """Resolve what the user asked for against this region's real plans: amount, then position, then duration/HD."""
    plans = dth.list_plans(region=region)
    if it.amount is not None:
        p = dth.find_plan_by_amount(it.amount, region=region)
        return Pick(plan=p) if p else Pick(missing=it.amount)
    if it.ordinal and 1 <= it.ordinal <= len(plans):
        return Pick(plan=plans[it.ordinal - 1])
    if it.months is not None or it.hd is not None:
        c = [p for p in plans if (it.months is None or p["months"] == it.months) and (it.hd is None or p["hd"] == it.hd)]
        if len(c) == 1:
            return Pick(plan=c[0])
        if len(c) > 1:
            if it.months is None:
                return Pick(ask=("ask_months", {}))
            regular = next((p for p in c if not p["hd"]), None)
            hd = next((p for p in c if p["hd"]), None)
            if regular and hd:
                return Pick(ask=("ask_quality", {"a": regular["amount"], "b": hd["amount"]}))
    return Pick()


def _dth_turn(s: Session, it: Intent, text: str, settings: Settings):
    lang, eng, st = s.language, it.engine, s.state

    if st == "IDENTIFYING_INTENT":
        if it.other_provider:
            return _resp(s, _t("unsupported", lang, p=it.other_provider), settings, eng)
        if it.provider:
            s.provider, s.state = dth.SUPPORTED_PROVIDER, "COLLECTING_SUBSCRIBER"
            return _dth_collect(s, it, settings)
        return _resp(s, _t("ask_provider", lang), settings, eng)

    if st == "COLLECTING_SUBSCRIBER":
        return _dth_collect(s, it, settings)

    if st == "SHOWING_PLANS":
        # merge with what was already said while narrowing down ("3 months" ... "HD")
        it.months = it.months if it.months is not None else s.pref_months
        it.hd = it.hd if it.hd is not None else s.pref_hd
        pick = _pick_plan(it, s.region)
        s.pref_months, s.pref_hd = (it.months, it.hd) if pick.ask else (None, None)
        if pick.plan:
            return _dth_select(s, pick.plan, settings, eng)
        if pick.missing is not None:
            plans = dth.list_plans(region=s.region)
            return _resp(s, _t("no_plan", lang, amt=pick.missing, read=pitch.amounts_read(plans)), settings, eng)
        if pick.ask:
            return _resp(s, _t(pick.ask[0], lang, **pick.ask[1]), settings, eng)
        if it.advice or sl.wants_best(text) or it.affirm:
            rec_plan = dth.get_plan(s.recommended_id) if s.recommended_id else None
            if rec_plan and (it.affirm or sl.wants_best(text)):
                return _dth_select(s, rec_plan, settings, eng)
        return _resp(s, _dth_plans_msg(s, "ask_plan", settings), settings, eng)

    cur = dth.get_plan(s.selected_plan_id) if s.selected_plan_id else None

    if st in {"PLAN_SELECTED", "AWAITING_CONFIRMATION"} | READY:
        pick = _pick_plan(it, s.region)
        if pick.missing is not None:
            s.state, s.selected_plan_id, s.selected_id, s.confirmed = "SHOWING_PLANS", None, None, False
            plans = dth.list_plans(region=s.region)
            return _resp(s, _t("no_plan", lang, amt=pick.missing, read=pitch.amounts_read(plans)), settings, eng)
        if pick.plan and pick.plan["id"] != s.selected_plan_id:  # user corrected the plan/amount
            return _dth_select(s, pick.plan, settings, eng)
        if pick.ask:
            return _resp(s, _t(pick.ask[0], lang, **pick.ask[1]), settings, eng)
        if it.deny:
            s.state, s.selected_plan_id, s.selected_id, s.confirmed = "SHOWING_PLANS", None, None, False
            return _resp(s, _dth_plans_msg(s, "denied", settings), settings, eng)
        mode, _ = effective_mode(settings)

        if st == "PLAN_SELECTED":
            if it.affirm:
                s.state = "AWAITING_CONFIRMATION"
                reply = _t("readback", lang, service=copy.SERVICE[copy.idx(lang)], ref=s.subscriber["ref"],
                           plan=pitch.pack_phrase(cur, lang), amt=cur["amount"], days=cur["validity_days"],
                           mode=_mode_line(mode, lang, settings))
                return _resp(s, reply, settings, eng)
            return _resp(s, _t("ask_continue", lang, amt=cur["amount"]), settings, eng)

        if st == "AWAITING_CONFIRMATION":
            if it.affirm:
                s.confirmed = True
                s.state = "DEMO_PAYMENT" if mode == "demo" else "PAYMENT_HANDOFF"
                return _resp(s, _t("confirmed_demo" if mode == "demo" else "confirmed_upi", lang), settings, eng)
            return _resp(s, _t("ambiguous", lang, amt=cur["amount"], service=copy.SERVICE[copy.idx(lang)]),
                         settings, eng)

        return _resp(s, _t("tap_button", lang), settings, eng)  # READY states: only the button moves forward

    s.reset()
    return _resp(s, _t("unclear", lang), settings, eng)


# ===================================================================================== generic flow
def _generic_select(s: Session, opt: dict, settings: Settings, engine: str):
    flow = flows.get(s.service)
    s.selected_id, s.state, s.confirmed = opt["id"], "OPTION_SELECTED", False
    return _resp(s, flow.selected_text(opt, s.slots, s.language), settings, engine)


def _generic_options(s: Session, settings: Settings):
    """Fetch, remember and rank the options for the current details. Returns (items, recommendation)."""
    flow = flows.get(s.service)
    res = flow.fetch(s.slots, settings)
    s.last_options, s.last_source = res.items, res
    rec = flow.recommend(res.items, s.slots, s.language) if res.items else advisor.Recommendation()
    s.recommended_id = rec.option_id
    s.slots["_reason"] = rec.reason
    return res.items, rec


def _generic_advance(s: Session, it: Intent, text: str, settings: Settings, lead: str = ""):
    """Ask for the next missing detail, or show the options with the advice."""
    flow = flows.get(s.service)
    lang, eng = s.language, it.engine

    miss = flows.missing(flow, s.slots)
    if miss:
        s.asking, s.state = miss, "COLLECTING"
        q = flow.ask[miss](s.slots, lang, settings)
        return _resp(s, (lead + " " if lead else "") + q, settings, eng)

    s.asking = None
    items, rec = _generic_options(s, settings)
    if not items:
        return _generic_no_match(s, settings, eng)

    s.state = "SHOWING_OPTIONS"
    body = [flow.lead(s.slots, lang), rec.text(cs.t("common", "suggest_lead", lang)),
            cs.t("common", "ask_which", lang)]
    reply = (lead + "\n" if lead else "") + "\n".join(p for p in body if p)
    return _resp(s, reply, settings, eng)


def _generic_no_match(s: Session, settings: Settings, engine: str):
    """Never dead-end: say what *is* available and reopen the detail that narrowed us to nothing."""
    lang = s.language
    if s.service == "bus":
        s.slots["to"] = None
        s.asking, s.state = "to", "COLLECTING"
        return _resp(s, cs.t("bus", "no_route", lang, opts=bus_booking.route_labels(lang)), settings, engine)
    if s.service == "movie":
        windows = movie_booking.available_windows(s.slots, settings)
        s.slots["when"] = None
        s.asking, s.state = "when", "COLLECTING"
        opts = ", ".join(movie_booking.window_label(w, lang) for w in windows) or cs.t("movie", "when_any", lang)
        return _resp(s, cs.t("movie", "no_shows_when", lang, opts=opts), settings, engine)
    s.slots["duration"] = None
    s.asking, s.state = "duration", "COLLECTING"
    return _resp(s, cs.t("mobile", "ask_duration", lang), settings, engine)


def _generic_turn(s: Session, it: Intent, text: str, settings: Settings):
    flow = flows.get(s.service)
    lang, eng = s.language, it.engine
    mode, _ = effective_mode(settings)

    # 1. absorb every detail this sentence carries (the user may answer three questions at once)
    before = dict(s.slots)
    updates = flows.extract(flow, text, s.slots, lang, s.asking)
    s.slots.update(updates)
    changed = {k for k, v in updates.items() if before.get(k) != v}

    # a detail that changes the shortlist re-opens the choice, so we never pay for yesterday's answer
    if changed & set(flow.required + ["ac", "sleeper", "tickets", "seats"]) and s.state in OPTION_STATES | {
            "AWAITING_CONFIRMATION"}:
        if changed & set(flow.required):
            s.selected_id, s.confirmed = None, False
            s.state = "COLLECTING"

    if s.service == "bus" and s.slots.get("from") and s.slots.get("from") == s.slots.get("to"):
        s.slots["to"] = None
        s.asking, s.state = "to", "COLLECTING"
        return _resp(s, cs.t("bus", "same_city", lang), settings, eng)

    if it.back and s.state in OPTION_STATES | {"AWAITING_CONFIRMATION"}:
        s.selected_id, s.confirmed, s.state = None, False, "COLLECTING"
        return _generic_advance(s, it, text, settings, lead=cs.t("common", "go_back", lang))

    if s.state in READY:
        return _resp(s, _t("tap_button", lang), settings, eng)

    if s.state in {"COLLECTING", "IDLE"}:
        return _generic_advance(s, it, text, settings)

    # 2. we already have a shortlist: refresh it (details may have changed) and work out what they chose
    items, rec = _generic_options(s, settings)
    if not items:
        return _generic_no_match(s, settings, eng)

    picked = flow.match(items, text, it, s.slots)
    if picked and picked["id"] != s.selected_id:
        return _generic_select(s, picked, settings, eng)

    if s.state == "SHOWING_OPTIONS":
        if sl.wants_best(text) or it.affirm:
            if rec.option:
                return _generic_select(s, rec.option, settings, eng)
        if it.advice:
            reply = rec.text(cs.t("common", "suggest_lead", lang)) + "\n" + cs.t("common", "ask_which", lang)
            return _resp(s, reply, settings, eng)
        body = [flow.lead(s.slots, lang), rec.text(cs.t("common", "suggest_lead", lang)),
                cs.t("common", "ask_which", lang)]
        return _resp(s, "\n".join(p for p in body if p), settings, eng)

    opt = _selected_option(s)
    if not opt:
        s.state = "SHOWING_OPTIONS"
        return _generic_advance(s, it, text, settings)
    total = flow.total_amount(opt, s.slots)

    if s.state == "OPTION_SELECTED":
        if it.deny:
            s.selected_id, s.state = None, "SHOWING_OPTIONS"
            return _generic_advance(s, it, text, settings, lead=_t("denied", lang))
        if it.advice:
            reply = rec.text(cs.t("common", "suggest_lead", lang)) + "\n" + cs.t("common", "ask_continue", lang,
                                                                                 amt=total)
            return _resp(s, reply, settings, eng)
        if it.affirm:
            s.state = "AWAITING_CONFIRMATION"
            reply = cs.t("common", "readback", lang, what=flow.readback_what(opt, s.slots, lang), amt=total,
                         mode=_mode_line(mode, lang, settings))
            return _resp(s, reply, settings, eng)
        return _resp(s, cs.t("common", "ask_continue", lang, amt=total), settings, eng)

    if s.state == "AWAITING_CONFIRMATION":
        if it.deny or it.back:
            s.selected_id, s.confirmed, s.state = None, False, "SHOWING_OPTIONS"
            return _generic_advance(s, it, text, settings, lead=_t("denied", lang))
        if it.advice:
            reply = rec.text(cs.t("common", "suggest_lead", lang)) + "\n" + cs.t("common", "ask_continue", lang,
                                                                                 amt=total)
            return _resp(s, reply, settings, eng)
        if it.affirm:
            ok, errors, _ = flow.validate(s.selected_id, s.slots)
            if not ok:
                s.selected_id, s.state = None, "SHOWING_OPTIONS"
                return _generic_advance(s, it, text, settings)
            s.confirmed = True
            s.state = "DEMO_PAYMENT" if mode == "demo" else "PAYMENT_HANDOFF"
            return _resp(s, _t("confirmed_demo" if mode == "demo" else "confirmed_upi", lang), settings, eng)
        return _resp(s, cs.t("common", "ask_continue", lang, amt=total), settings, eng)

    s.state = "SHOWING_OPTIONS"
    return _generic_advance(s, it, text, settings)


# ===================================================================================== entry point
def _set_region(s: Session, lang: str, text: str):
    if lang in REGION_OF:
        s.region = REGION_OF[lang]
        return
    low = text.lower()  # English mode: follow an explicit mention, otherwise keep what we had
    if "kannada" in low or "ಕನ್ನಡ" in text:
        s.region = "kannada"
    elif "telugu" in low or "తెలుగు" in text:
        s.region = "telugu"


def handle(session_id, text: str, language: str, settings: Settings) -> dict:
    lang = language if language in LANGS else "te-en"
    s = get_session(session_id, lang)
    s.language = lang
    _set_region(s, lang, text or "")
    if s.service == "dth":
        s.slots["region"] = s.region
    if not (text or "").strip():
        return _resp(s, _t("empty", lang), settings)

    it = get_intent_provider(settings).extract_intent(text, {"state": s.state, "service": s.service})
    eng = it.engine

    if it.cancel:
        was_terminal = s.state in TERMINAL
        s.reset()
        return _resp(s, _t("restarted" if was_terminal else "cancelled", lang), settings, eng)

    if s.state in TERMINAL:
        if it.service or it.recharge or it.provider:
            s.reset()
        else:
            return _resp(s, _t("done", lang), settings, eng)

    # The user can switch service at any time, but only when they actually ask for one ("bus ticket kavali"),
    # so an answer like "I watch OTT movies" inside the mobile flow is not mistaken for movie booking.
    if it.service and it.service != s.service:
        if s.service is None or router.is_service_request(text):
            return _start(s, it.service, settings, it, text)

    if s.service is None:
        if it.out_of_scope:
            s.state = "CHOOSING_SERVICE"
            return _resp(s, cs.t("common", "out_of_scope", lang,
                                 svc=cs.out_of_scope_name(it.out_of_scope, lang)), settings, eng)
        if it.ambiguous_service:
            s.state = "CHOOSING_SERVICE"
            low = (text or "").lower()
            ticket_words = ("ticket", "టికెట్", "ಟಿಕೆಟ್")
            key = "which_ticket" if any(w in low for w in ticket_words) else "which_recharge"
            return _resp(s, cs.t("common", key, lang), settings, eng)
        if it.other_provider:
            return _resp(s, _t("unsupported", lang, p=it.other_provider), settings, eng)
        s.state = "CHOOSING_SERVICE"
        key = "greet_lang" if not (text or "").strip() else "choose_service"
        if it.recharge:
            key = "which_recharge"
        return _resp(s, cs.t("common", key, lang), settings, eng)

    if it.out_of_scope and s.state in CHOOSING:
        return _resp(s, cs.t("common", "out_of_scope", lang,
                             svc=cs.out_of_scope_name(it.out_of_scope, lang)), settings, eng)

    if s.service == "dth":
        return _dth_turn(s, it, text, settings)
    return _generic_turn(s, it, text, settings)


# ===================================================================================== for api/payments.py
def build_order(s: Session):
    """(ok, errors, order) - the backend's own view of what is being paid for. The amount is computed here."""
    opt = _selected_option(s)
    if not opt:
        return False, ["Nothing is selected."], None
    if s.service == "dth":
        if not s.subscriber:
            return False, ["No subscriber on this session."], None
        ok, errors, plan, sub = dth.validate_selection(dth.SUPPORTED_PROVIDER, s.selected_plan_id,
                                                       s.subscriber["ref"])
        if not ok:
            return False, errors, None
        return True, [], {"service": "dth", "provider": dth.SUPPORTED_PROVIDER, "plan_id": plan["id"],
                          "plan_name": plan["name"], "amount": plan["amount"], "account_ref": sub["ref"]}
    flow = flows.get(s.service)
    ok, errors, item = flow.validate(s.selected_id, s.slots)
    if not ok:
        return False, errors, None
    summary = flow.build_summary(item, s.slots, "demo", None)
    return True, [], {"service": s.service, "provider": summary["account_name"], "plan_id": summary["plan_id"],
                      "plan_name": summary["plan_name"], "amount": summary["amount"],
                      "account_ref": summary["account_ref"]}


def summary_for(s: Session, mode: str, payee) -> Optional[dict]:
    return _summary(s, mode, payee)
