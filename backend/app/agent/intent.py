"""Intent extraction behind a provider interface.

RuleIntentProvider is deterministic and needs no keys (the demo path).
LlmIntentProvider (Anthropic/OpenAI) only supplies *semantic flags*; amounts and subscriber refs always come
from regex on the user's own text, so an LLM cannot invent a number. The LLM never calls payment/recharge code.
"""
import json
import re
from dataclasses import dataclass, field
from typing import Optional

import httpx

from ..config import Settings
from ..services import router
from . import slots as slot_rules
from .numbers import parse_amount_words, small_number

TOKEN_RE = re.compile(r"[A-Za-z0-9\u20B9\u0C00-\u0CFF]+")  # Latin, digits, rupee sign, Telugu + Kannada scripts

AFFIRM = {"yes", "yeah", "yep", "ok", "okay", "sare", "sari", "avunu", "avnu", "ounu", "confirm", "continue",
          "proceed", "correct", "sure", "haan", "haudu", "houdu", "howdu",
          "అవును", "అవునండి", "సరే", "ఔను", "ఓకే", "కన్ఫర్మ్", "కంటిన్యూ", "కొనసాగించండి",
          "ಹೌದು", "ಸರಿ", "ಓಕೆ", "ಕನ್ಫರ್ಮ್", "ಕಂಟಿನ್ಯೂ", "ಮುಂದುವರಿಸಿ"}
DENY = {"no", "nope", "not", "vaddu", "vadhu", "kadu", "kaadu", "kaadhu", "kadhu", "wait", "aagandi", "ledu",
        "beda", "bedha", "illa", "alla",
        "వద్దు", "కాదు", "ఆగండి", "లేదు", "ಬೇಡ", "ಇಲ್ಲ", "ಅಲ್ಲ", "ನಿಲ್ಲಿಸಿ"}
CANCEL = {"cancel", "restart", "reset", "stop", "quit", "exit", "raddu", "radhu",
          "రద్దు", "క్యాన్సిల్", "ರದ್ದು", "ಕ್ಯಾನ್ಸಲ್", "ಕ್ಯಾನ್ಸೆಲ್"}
OTHER_PROVIDERS = ["tata play", "tataplay", "tata sky", "dish tv", "dishtv", "airtel digital", "d2h", "videocon"]
SUN_RE = re.compile(r"sun\s*direct|sun\s*dth|(సన్|ಸನ್)\s*(డైర|ಡೈರ)")
RECHARGE_RE = re.compile(r"recharge|rechage|renew|(రీ|రి)[ఛచ]ార్|(ರೀ|ರಿ)[ಚಛ]ಾರ್")
DEMO_WORDS = ["demo", "డెమో", "ಡೆಮೊ", "ಡೆಮೋ"]
ORD = {"first": 1, "1st": 1, "okati": 1, "modati": 1, "ఒకటి": 1, "మొదటి": 1, "ondu": 1, "modalu": 1, "ಒಂದು": 1, "ಮೊದಲ": 1, "ಮೊದಲನೇ": 1,
       "second": 2, "2nd": 2, "rendu": 2, "rendo": 2, "రెండు": 2, "రెండవ": 2, "eradu": 2, "ಎರಡು": 2, "ಎರಡನೇ": 2,
       "third": 3, "3rd": 3, "moodu": 3, "mudu": 3, "మూడు": 3, "మూడవ": 3, "mooru": 3, "ಮೂರು": 3, "ಮೂರನೇ": 3,
       "fourth": 4, "4th": 4, "naalugu": 4, "nalugu": 4, "నాలుగు": 4, "నాలుగవ": 4, "naalku": 4, "ನಾಲ್ಕು": 4, "ನಾಲ್ಕನೇ": 4}
MONTH_WORDS = {"month", "months", "nela", "nelalu", "nelala", "nelalaku", "thingalu", "tingalu", "tingala",
               "నెల", "నెలల", "నెలలు", "నెలకి", "నెలకు", "ತಿಂಗಳ", "ತಿಂಗಳು", "ತಿಂಗಳಿನ", "ತಿಂಗಳಿಗೆ"}
MONTHLY_WORDS = {"monthly", "నెలవారీ", "ತಿಂಗಳಿಗೊಮ್ಮೆ"}
HD_SQUASHED = ["హెచ్డి", "హెచ్డీ", "ఎచ్డి", "ఎచ్డీ", "ఎచ్‌డి", "ಹೆಚ್ಡಿ", "ಎಚ್ಡಿ", "ಹೆಚ್ಡೀ"]
REGULAR_WORDS = {"normal", "regular", "basic", "సాధారణ", "నార్మల్", "ಸಾಮಾನ್ಯ", "ನಾರ್ಮಲ್"}
SUBREF_RE = re.compile(r"sd[\s-]?demo[\s-]?(\d{4})", re.I)
LONGNUM_RE = re.compile(r"\b\d{8,12}\b")
AMOUNT_RE = re.compile(r"(?<![\d])(\d{2,5})(?![\d])")  # up to 5 digits: yearly mobile packs, bus fares
DAYS_RE = re.compile(r"\d+\s*(?:days?|రోజు\w*|ದಿನ\w*|rojulu|dinagalu)", re.I)  # "90 days" is a validity, not an amount
ZW = re.compile(r"[\s\u200c\u200d]+")


@dataclass
class Intent:
    recharge: bool = False
    cancel: bool = False
    affirm: bool = False
    deny: bool = False
    provider: Optional[str] = None
    other_provider: Optional[str] = None
    amount: Optional[int] = None
    subscriber_ref: Optional[str] = None
    use_demo: bool = False
    ordinal: Optional[int] = None
    months: Optional[int] = None   # 1 or 3 when the user asked for a duration ("3 nelalu", "మూడు నెలల")
    hd: Optional[bool] = None      # True = wants HD, False = wants the regular pack, None = not said
    service: Optional[str] = None  # dth | mobile | movie | bus, when the sentence names one of the four
    out_of_scope: Optional[str] = None  # a service this prototype does not do (electricity, train, ...)
    ambiguous_service: bool = False     # "recharge" / "ticket" with nothing to say which one
    advice: bool = False           # "which is better?", "చివరికి ఏది తీసుకోమంటారు?"
    back: bool = False             # "go back" / "change that"
    engine: str = "rules"


def _extract_ref_and_amount(text: str):
    ref = None
    work = text
    m = SUBREF_RE.search(work)
    if m:
        ref = f"SD-DEMO-{m.group(1)}"
        work = work[:m.start()] + " " + work[m.end():]
    else:
        m = LONGNUM_RE.search(work)
        if m:
            ref = m.group(0)
            work = work[:m.start()] + " " + work[m.end():]
    work = DAYS_RE.sub(" ", work)
    amt = AMOUNT_RE.search(work.replace("\u20B9", " "))
    return ref, (int(amt.group(1)) if amt else None)


def _extract_months(tokens: list) -> Optional[int]:
    for i, t in enumerate(tokens):
        if t in MONTH_WORDS and i > 0:
            n = small_number(tokens[i - 1])
            if n in (1, 3):
                return n
        if t in MONTHLY_WORDS:
            return 1
    return None


class RuleIntentProvider:
    name = "rules"

    def extract_intent(self, message: str, context: dict) -> Intent:
        text = (message or "").strip()
        low = text.lower()
        tokens = [t.lower() for t in TOKEN_RE.findall(text)]
        tokset = set(tokens)
        it = Intent(engine="rules")
        it.cancel = bool(tokset & CANCEL) or "start over" in low
        it.recharge = bool(RECHARGE_RE.search(low))
        if SUN_RE.search(low):
            it.provider = "Sun Direct"
        for p in OTHER_PROVIDERS:
            if p in low:
                it.other_provider = p.title()
        it.use_demo = any(w in low for w in DEMO_WORDS)
        it.subscriber_ref, it.amount = _extract_ref_and_amount(text)
        if it.amount is None and not it.subscriber_ref:
            it.amount = parse_amount_words(tokens)  # spoken Telugu/Kannada amounts, e.g. "రెండు వందల యాభై"
        has_digit = any(ch.isdigit() for ch in text)
        has_amount = it.amount is not None
        it.months = _extract_months(tokens)
        squashed = ZW.sub("", low)
        if re.search(r"\bhd\b", low) or any(h in squashed for h in HD_SQUASHED):
            it.hd = True
        elif tokset & REGULAR_WORDS or "sd" in tokset and not it.subscriber_ref:
            it.hd = False
        it.deny = bool(tokset & DENY) and not it.cancel
        # Strict affirm: short, has an affirmative token, no denial, no numbers (so "yes 250 not 299" never confirms).
        it.affirm = (bool(tokset & AFFIRM) and not it.deny and not has_digit and not has_amount
                     and len(tokens) <= 6 and not it.cancel and it.months is None and it.hd is None)
        if it.months is None and it.hd is None and not has_amount:  # "3 nelalu" / "HD" must not read as "the third plan"
            for t in tokens:
                if t in ORD:
                    it.ordinal = ORD[t]
                    break
        if it.ordinal is None and len(tokens) == 1 and tokens[0] in {"1", "2", "3", "4"}:
            it.ordinal = int(tokens[0])
            it.amount = None
        # which of the four services, and the three "conversation control" flags
        it.service = router.detect_service(text)
        it.out_of_scope = router.detect_out_of_scope(text)
        it.ambiguous_service = it.service is None and router.is_ambiguous(text)
        it.advice = slot_rules.wants_advice(text)
        it.back = slot_rules.wants_back(text) and not it.cancel
        return it


SYSTEM_PROMPT = (
    "You classify one user message in a Telugu-English, Kannada-English or English voice assistant that does "
    "mobile recharge, DTH recharge, movie tickets and bus tickets "
    "(the message may be in Telugu or Kannada script). "
    "Reply with ONLY a JSON object, no prose, with boolean keys recharge, cancel, affirm, deny, use_demo; "
    "provider (\"Sun Direct\" or null); other_provider (string or null); ordinal (1, 2, 3, 4 or null); "
    "months (1 or 3 if the user asked for that duration, else null); hd (true if they want HD, false if they want "
    "the regular pack, else null); service (one of \"dth\", \"mobile\", \"movie\", \"bus\" or null). "
    "affirm is true only for a clear, short 'yes/continue/confirm' with no numbers and no objection. "
    "Do not output amounts or account ids."
)


class LlmIntentProvider:
    def __init__(self, settings: Settings):
        self.s = settings
        self.name = settings.llm_provider
        self._rules = RuleIntentProvider()

    def _call(self, message: str, context: dict) -> dict:
        user = json.dumps({"state": context.get("state"), "message": message}, ensure_ascii=False)
        if self.s.llm_provider == "anthropic":
            r = httpx.post("https://api.anthropic.com/v1/messages", timeout=8,
                           headers={"x-api-key": self.s.llm_api_key, "anthropic-version": "2023-06-01"},
                           json={"model": self.s.llm_model, "max_tokens": 200, "system": SYSTEM_PROMPT,
                                 "messages": [{"role": "user", "content": user}]})
            r.raise_for_status()
            raw = "".join(b.get("text", "") for b in r.json().get("content", []))
        else:  # openai
            r = httpx.post("https://api.openai.com/v1/chat/completions", timeout=8,
                           headers={"Authorization": f"Bearer {self.s.llm_api_key}"},
                           json={"model": self.s.llm_model, "response_format": {"type": "json_object"},
                                 "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                              {"role": "user", "content": user}]})
            r.raise_for_status()
            raw = r.json()["choices"][0]["message"]["content"]
        raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
        return json.loads(raw)

    def extract_intent(self, message: str, context: dict) -> Intent:
        base = self._rules.extract_intent(message, context)
        try:
            d = self._call(message, context)
            it = Intent(engine="llm")
            for k in ("recharge", "cancel", "affirm", "deny", "use_demo"):
                setattr(it, k, bool(d.get(k, False)))
            it.provider = "Sun Direct" if d.get("provider") == "Sun Direct" else None
            it.other_provider = d.get("other_provider") if isinstance(d.get("other_provider"), str) else None
            o = d.get("ordinal")
            it.ordinal = o if o in (1, 2, 3, 4) else None
            m = d.get("months")
            it.months = m if m in (1, 3) else None
            it.hd = d.get("hd") if isinstance(d.get("hd"), bool) else None
            # numbers / ids only from regex on the user's own text
            it.amount, it.subscriber_ref = base.amount, base.subscriber_ref
            # the service, the out-of-scope label and the control flags stay deterministic
            it.service = d.get("service") if d.get("service") in router.SERVICE_PATTERNS else base.service
            it.out_of_scope, it.ambiguous_service = base.out_of_scope, base.ambiguous_service
            it.advice, it.back = base.advice, base.back
            if base.amount is not None or base.subscriber_ref or it.months is not None or it.hd is not None:
                it.affirm = False
            return it
        except Exception:
            base.engine = "rules (LLM unavailable, fell back)"
            return base


def get_intent_provider(s: Settings):
    if s.llm_provider in {"anthropic", "openai"} and s.llm_api_key and s.llm_model:
        return LlmIntentProvider(s)
    return RuleIntentProvider()
