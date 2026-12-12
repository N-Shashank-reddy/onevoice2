"""Pulling the *details* out of what the user said: phone number, operator, city, film, route, date, comfort,
time of day, ticket count, how they use their phone.

Deterministic regex / vocabulary matching over Telugu, Kannada and Latin-script code-mixed speech. Names of real
things (cities, films, operators, bus stops) are matched against the backend's own data files, in all three
scripts, so the assistant can never "recognise" something that is not in the catalogue. An LLM is never asked
for any of these values.
"""
import re
from functools import lru_cache
from typing import Optional

from ..services import bus_booking as bus
from ..services import mobile_recharge as mob
from ..services import movie_booking as mov

ZW = re.compile(r"[​-‏‪-‮]")
PHONE_RE = re.compile(r"(?<!\d)([6-9]\d{9})(?!\d)")
SPACED_PHONE_RE = re.compile(r"(?<!\d)([6-9](?:[\s-]?\d){9})(?!\d)")
DEMO_WORDS = ("demo", "డెమో", "ಡೆಮೊ", "ಡೆಮೋ", "సాంపిల్", "ಮಾದರಿ")


def norm(text: str) -> str:
    return ZW.sub("", (text or "")).lower().strip()


# ------------------------------------------------------------------------------------- mobile
OPERATOR_WORDS = {
    "jio": ("jio", "geo", "జియో", "ಜಿಯೋ"),
    "airtel": ("airtel", "air tel", "ఎయిర్‌టెల్", "ఎయిర్ టెల్", "ఏర్టెల్", "ಏರ್‌ಟೆಲ್", "ಏರ್ ಟೆಲ್"),
    "vi": ("vodafone", "idea", "వీఐ", "వొడాఫోన్", "ఐడియా", "ವಿಐ", "ವೊಡಾಫೋನ್", "ಐಡಿಯಾ"),
    "bsnl": ("bsnl", "బీఎస్ఎన్ఎల్", "బిఎస్ఎన్ఎల్", "ಬಿಎಸ್ಎನ್ಎಲ್"),
}
USAGE_WORDS = {
    "data": ("data", "internet", "youtube", "డేటా", "ఇంటర్నెట్", "యూట్యూబ్", "ಡೇಟಾ", "ಇಂಟರ್ನೆಟ್", "ಯೂಟ್ಯೂಬ್"),
    "calls": ("call", "calls", "talk", "voice", "మాట్లాడ", "కాల్", "కాల్స్", "ಕಾಲ್", "ಕಾಲ್ಸ್", "ಮಾತನಾಡ"),
    "ott": ("ott", "netflix", "hotstar", "prime", "movie", "cinema", "ఓటీటీ", "సినిమా", "హాట్‌స్టార్",
            "ಒಟಿಟಿ", "ಸಿನಿಮಾ", "ಹಾಟ್‌ಸ್ಟಾರ್"),
}
DURATION_WORDS = {
    "year": ("year", "annual", "yearly", "365", "ఏడాది", "సంవత్సర", "ವರ್ಷ", "ಸಂವತ್ಸರ"),
    "medium": ("3 month", "three month", "two month", "2 month", "84", "56", "90", "మూడు నెల", "రెండు నెల",
               "ಮೂರು ತಿಂಗಳ", "ಎರಡು ತಿಂಗಳ"),
    "short": ("month", "28", "30", "one month", "1 month", "నెల", "ఒక నెల", "ತಿಂಗಳ", "ಒಂದು ತಿಂಗಳ"),
}


def phone(text: str) -> Optional[str]:
    """A 10-digit Indian mobile number, also when the STT spaced the digits out."""
    t = text or ""
    m = PHONE_RE.search(t)
    if m:
        return m.group(1)
    m = SPACED_PHONE_RE.search(t)
    if m:
        digits = re.sub(r"\D", "", m.group(1))
        return digits if len(digits) == 10 else None
    return None


def wants_demo(text: str) -> bool:
    low = norm(text)
    return any(w in low for w in DEMO_WORDS)


def _match_words(text: str, table: dict) -> Optional[str]:
    low = norm(text)
    best, pos = None, len(low) + 1
    for key, words in table.items():
        for w in words:
            i = low.find(w)
            if i >= 0 and i < pos:
                best, pos = key, i
    return best


def operator(text: str) -> Optional[str]:
    low = norm(text)
    # "vi" is two letters: only accept it as a standalone word so "video"/"vijayawada" never match
    for key, words in OPERATOR_WORDS.items():
        for w in words:
            if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low):
                return key
    if re.search(r"(?<![a-z])vi(?![a-z])", low):
        return "vi"
    return None


def usage(text: str) -> Optional[str]:
    return _match_words(text, USAGE_WORDS)


def duration(text: str) -> Optional[str]:
    return _match_words(text, DURATION_WORDS)


# ------------------------------------------------------------------------------------- places / films
def _name_variants(obj: dict) -> list:
    out = []
    for key in ("en", "te", "kn"):
        v = obj.get(key)
        if v:
            # "Hyderabad" and "PVR Orion Mall, Rajajinagar" -> match on the leading word(s)
            out.append(norm(v.split(",")[0]))
    return out


@lru_cache(maxsize=1)
def _city_index() -> list:
    rows = []
    for c in mov.cities():
        rows.append((c["id"], _name_variants(c["name"]) + [c["id"]]))
    return rows


@lru_cache(maxsize=1)
def _place_index() -> list:
    rows = []
    for p in bus.places():
        rows.append((p["id"], _name_variants(p["name"]) + [p["id"]]))
    return rows


ALIASES = {
    "hyderabad": ("hyd", "bhagyanagar", "హైదరబాద్", "ಹೈದ್ರಾಬಾದ್"),
    "bengaluru": ("bangalore", "bengluru", "బెంగుళూరు", "బెంగళూర్", "ಬೆಂಗಳೂರ್", "ಬೆಂಗಳುರು"),
    "mysuru": ("mysore", "మైసూర్", "ಮೈಸೂರ್"),
    "mangaluru": ("mangalore", "మంగళూర్", "ಮಂಗಳೂರ್"),
    "vijayawada": ("bezawada", "విజయవాడా", "ವಿಜಯವಾಡಾ"),
    "tirupati": ("tirumala", "తిరుమల", "ತಿರುಮಲ"),
}


def _find_all(text: str, index: list) -> list:
    """Every catalogue id mentioned, in the order they appear in the sentence."""
    low = norm(text)
    hits = []
    for pid, names in index:
        pos = min([low.find(n) for n in list(names) + list(ALIASES.get(pid, ())) if n and low.find(n) >= 0]
                  or [-1])
        if pos >= 0:
            hits.append((pos, pid))
    return [pid for _, pid in sorted(hits)]


def city(text: str) -> Optional[str]:
    hits = _find_all(text, _city_index())
    return hits[0] if hits else None


def places(text: str) -> list:
    return _find_all(text, _place_index())


MOVIE_ALIASES = {
    "MV-PUSHPA2": ("pushpa", "పుష్ప", "ಪುಷ್ಪ"),
    "MV-KALKI": ("kalki", "కల్కి", "ಕಲ್ಕಿ"),
    "MV-HANUMAN": ("hanuman", "hanu man", "హనుమాన్", "ಹನುಮಾನ್"),
    "MV-SANKRANTHI": ("sankranthi", "sankranti", "సంక్రాంతి", "ಸಂಕ್ರಾಂತಿ"),
    "MV-KANTARA1": ("kantara", "కాంతార", "ಕಾಂತಾರ"),
    "MV-KGF2": ("kgf", "కేజీఎఫ్", "ಕೆಜಿಎಫ್"),
    "MV-MAX": ("max", "మ్యాక్స్", "ಮ್ಯಾಕ್ಸ್"),
}


def movie(text: str, city_id: Optional[str] = None) -> Optional[str]:
    low = norm(text)
    pool = mov.movies(city_id)
    best, pos = None, len(low) + 1
    for m in pool:
        names = [n for n in _name_variants(m["title"])] + list(MOVIE_ALIASES.get(m["id"], ()))
        for n in names:
            n = n.split("(")[0].strip()
            if len(n) < 3:
                continue
            i = low.find(n)
            if i >= 0 and i < pos:
                best, pos = m["id"], i
    return best


# ------------------------------------------------------------------------------------- when / how many
WHEN_WORDS = {
    "morning": ("morning", "ఉదయం", "పొద్దున", "ಬೆಳಿಗ್ಗೆ", "ಬೆಳ್ಳಗ್ಗೆ"),
    "afternoon": ("afternoon", "noon", "మధ్యాహ్నం", "ಮಧ್ಯಾಹ್ನ"),
    "evening": ("evening", "సాయంత్రం", "సాయంకాలం", "ಸಂಜೆ"),
    "night": ("night", "రాత్రి", "ರಾತ್ರಿ"),
}
DATE_WORDS = {
    "day_after": ("day after", "ఎల్లుండి", "ఎల్లుండీ", "ನಾಡಿದ್ದು", "ನಾಡಿದ್ದ"),
    "tomorrow": ("tomorrow", "రేపు", "రేపటి", "ನಾಳೆ"),
    "today": ("today", "tonight", "ఈ రోజు", "ఇవాళ", "ఈరోజు", "ఈ రాత్రి", "ಇಂದು", "ಇವತ್ತು", "ಈ ರಾತ್ರಿ"),
}
COUNT_WORDS = {1: ("one", "ఒక", "ఒకటి", "ಒಂದು"), 2: ("two", "రెండు", "ಎರಡು"), 3: ("three", "మూడు", "ಮೂರು"),
               4: ("four", "నాలుగు", "ನಾಲ್ಕು"), 5: ("five", "ఐదు", "ಐದು"), 6: ("six", "ఆరు", "ಆರು")}
COUNT_UNITS = ("ticket", "tickets", "seat", "seats", "టికెట్", "టికెట్లు", "సీటు", "సీట్లు", "ಟಿಕೆಟ್", "ಸೀಟು", "ಸೀಟುಗಳು")


def when(text: str) -> Optional[str]:
    return _match_words(text, WHEN_WORDS)


def date_key(text: str) -> Optional[str]:
    return _match_words(text, DATE_WORDS)


def count(text: str, maximum: int = 10) -> Optional[int]:
    """'2 tickets' / 'రెండు టికెట్లు' - only when a ticket/seat word is nearby, so a price is never read as a count."""
    low = norm(text)
    if not any(u in low for u in COUNT_UNITS):
        return None
    m = re.search(r"(?<!\d)(\d{1,2})(?!\d)", low)
    if m and 1 <= int(m.group(1)) <= maximum:
        return int(m.group(1))
    for n, words in COUNT_WORDS.items():
        if n <= maximum and any(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low) for w in words):
            return n
    return None


# ------------------------------------------------------------------------------------- bus comfort
AC_YES = ("ac ", " ac", "a/c", "ఏసీ", "ఏ సి", "ಎಸಿ", "ಏಸಿ")
AC_NO = ("non ac", "non-ac", "nonac", "ordinary", "normal", "నాన్ ఏసీ", "సాధారణ", "ನಾನ್ ಎಸಿ", "ಸಾಮಾನ್ಯ")
SLEEPER_YES = ("sleeper", "స్లీపర్", "పడుకు", "ಸ್ಲೀಪರ್", "ಮಲಗ")
SLEEPER_NO = ("seater", "sitting", "సీటర్", "కూర్చు", "ಸೀಟರ್", "ಕೂರು")


def ac(text: str) -> Optional[bool]:
    low = norm(text)
    if any(w in low for w in AC_NO):
        return False
    if any(w in low for w in AC_YES):
        return True
    return None


def sleeper(text: str) -> Optional[bool]:
    low = norm(text)
    if any(w in low for w in SLEEPER_NO):
        return False
    if any(w in low for w in SLEEPER_YES):
        return True
    return None


# ------------------------------------------------------------------------------------- misc
ADVICE_WORDS = ("which is better", "what do you suggest", "recommend", "suggest", "best", "better",
                "ఏది మంచిది", "ఏది బెటర్", "ఏది తీసుకోమంటారు", "చివరికి ఏది", "మీరే చెప్పండి", "సలహా",
                "ಯಾವುದು ಒಳ್ಳೆಯದು", "ಯಾವುದು ಬೆಟರ್", "ಯಾವುದು ತೆಗೆದುಕೊಳ್ಳಲಿ", "ನೀವೇ ಹೇಳಿ", "ಸಲಹೆ")
BACK_WORDS = ("go back", "back", "previous", "change", "వెనక్కి", "వెనకకి", "మార్చు", "మార్చండి",
              "ಹಿಂದಕ್ಕೆ", "ಬದಲಾಯಿಸಿ", "ಬದಲು")


def wants_advice(text: str) -> bool:
    low = norm(text)
    return any(w in low for w in ADVICE_WORDS)


BEST_WORDS = ("you suggested", "the one you", "recommended", "best for me", "మీరు చెప్పిన", "మీరు చెప్పింద",
              "మీరు చెప్పిందే", "ನೀವು ಹೇಳಿದ", "ನೀವು ಹೇಳಿದ್ದೇ")


def wants_best(text: str) -> bool:
    """'I'll take the one you suggested' - the chip under a 'Best for you' badge."""
    low = norm(text)
    return any(w in low for w in BEST_WORDS)


def wants_back(text: str) -> bool:
    low = norm(text)
    return any(w in low for w in BACK_WORDS)
