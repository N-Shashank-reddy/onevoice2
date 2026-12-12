"""Numbers <-> words for Telugu and Kannada, plus `speechify` (text prepared for the TTS engine).

Why this exists: a TTS engine reads "₹299" with an English/neutral accent unless the amount is written the way a
local speaker would say it. `speechify` rewrites digits and the rupee sign into native-script number words so the
voice sounds regional. The on-screen text keeps digits.

`parse_amount_words` goes the other way: it understands spoken amounts such as "రెండు వందల యాభై" (250) in STT output.

v0.3.0: extended from 999 to 99999 because mobile, bus and movie amounts run into four and five digits
(e.g. ₹3599 yearly mobile packs, ₹1450 bus fares).
"""
import re
from typing import Optional

# ----------------------------------------------------------------------------------------- Telugu
TE_UNITS = {1: "ఒకటి", 2: "రెండు", 3: "మూడు", 4: "నాలుగు", 5: "ఐదు", 6: "ఆరు", 7: "ఏడు", 8: "ఎనిమిది", 9: "తొమ్మిది"}
TE_TEENS = {10: "పది", 11: "పదకొండు", 12: "పన్నెండు", 13: "పదమూడు", 14: "పద్నాలుగు", 15: "పదిహేను",
            16: "పదహారు", 17: "పదిహేడు", 18: "పద్దెనిమిది", 19: "పంతొమ్మిది"}
TE_TENS = {2: "ఇరవై", 3: "ముప్పై", 4: "నలభై", 5: "యాభై", 6: "అరవై", 7: "డెబ్బై", 8: "ఎనభై", 9: "తొంభై"}
TE_DIGITS = ["సున్నా"] + [TE_UNITS[i] for i in range(1, 10)]
TE_THOUSAND = "వెయ్యి"        # standalone 1000
TE_THOUSANDS = "వేలు"         # standalone n-thousand ("రెండు వేలు")
TE_THOUSANDS_STEM = "వేల"     # followed by a remainder ("రెండు వేల ఐదు వందలు")

# ----------------------------------------------------------------------------------------- Kannada
KN_UNITS = {1: "ಒಂದು", 2: "ಎರಡು", 3: "ಮೂರು", 4: "ನಾಲ್ಕು", 5: "ಐದು", 6: "ಆರು", 7: "ಏಳು", 8: "ಎಂಟು", 9: "ಒಂಬತ್ತು"}
KN_TEENS = {10: "ಹತ್ತು", 11: "ಹನ್ನೊಂದು", 12: "ಹನ್ನೆರಡು", 13: "ಹದಿಮೂರು", 14: "ಹದಿನಾಲ್ಕು", 15: "ಹದಿನೈದು",
            16: "ಹದಿನಾರು", 17: "ಹದಿನೇಳು", 18: "ಹದಿನೆಂಟು", 19: "ಹತ್ತೊಂಬತ್ತು"}
# tens as a *stem* (ends in an inherent "a"); a unit is fused on with vowel sandhi, e.g. ಎಪ್ಪತ್ತ + ಐದು = ಎಪ್ಪತ್ತೈದು
KN_TENS_STEM = {2: "ಇಪ್ಪತ್ತ", 3: "ಮೂವತ್ತ", 4: "ನಲವತ್ತ", 5: "ಐವತ್ತ", 6: "ಅರವತ್ತ", 7: "ಎಪ್ಪತ್ತ", 8: "ಎಂಬತ್ತ", 9: "ತೊಂಬತ್ತ"}
KN_HUND_STEM = {1: "ನೂರ", 2: "ಇನ್ನೂರ", 3: "ಮುನ್ನೂರ", 4: "ನಾನೂರ", 5: "ಐನೂರ", 6: "ಆರುನೂರ", 7: "ಏಳುನೂರ", 8: "ಎಂಟುನೂರ", 9: "ಒಂಬೈನೂರ"}
KN_DIGITS = ["ಸೊನ್ನೆ"] + [KN_UNITS[i] for i in range(1, 10)]
KN_THOUSAND = "ಸಾವಿರ"
KN_THOUSAND_STEM = "ಸಾವಿರದ"   # followed by a remainder ("ಮೂರು ಸಾವಿರದ ಐನೂರ")
_KN_MATRA = {"ಒ": "ೊ", "ಎ": "ೆ", "ಐ": "ೈ", "ಆ": "ಾ", "ಏ": "ೇ"}
_U = "ು"  # Kannada vowel sign u: stem + u = standalone form (ಎಪ್ಪತ್ತ -> ಎಪ್ಪತ್ತು)


def _kn_fuse(stem: str, unit: str) -> str:
    first = unit[0]
    return stem + _KN_MATRA[first] + unit[1:] if first in _KN_MATRA else stem + unit


def _te_below100(n: int) -> str:
    if n < 10:
        return TE_UNITS[n]
    if n < 20:
        return TE_TEENS[n]
    t, u = divmod(n, 10)
    return TE_TENS[t] + (" " + TE_UNITS[u] if u else "")


def _kn_below100(n: int) -> str:
    if n < 10:
        return KN_UNITS[n]
    if n < 20:
        return KN_TEENS[n]
    t, u = divmod(n, 10)
    return _kn_fuse(KN_TENS_STEM[t], KN_UNITS[u]) if u else KN_TENS_STEM[t] + _U


def _te_below1000(n: int) -> str:
    if n < 100:
        return _te_below100(n)
    h, r = divmod(n, 100)
    if r == 0:
        return "వంద" if h == 1 else f"{TE_UNITS[h]} వందలు"
    return ("నూట" if h == 1 else f"{TE_UNITS[h]} వందల") + " " + _te_below100(r)


def _kn_below1000(n: int) -> str:
    if n < 100:
        return _kn_below100(n)
    h, r = divmod(n, 100)
    return KN_HUND_STEM[h] + _U if r == 0 else KN_HUND_STEM[h] + " " + _kn_below100(r)


def _te_words(n: int) -> str:
    """1..99999 in Telugu words."""
    if n < 1000:
        return _te_below1000(n)
    th, r = divmod(n, 1000)
    if r == 0:
        return TE_THOUSAND if th == 1 else f"{_te_below100(th)} {TE_THOUSANDS}"
    head = TE_THOUSAND if th == 1 else f"{_te_below100(th)} {TE_THOUSANDS_STEM}"
    return head + " " + _te_below1000(r)


def _kn_words(n: int) -> str:
    """1..99999 in Kannada words."""
    if n < 1000:
        return _kn_below1000(n)
    th, r = divmod(n, 1000)
    if r == 0:
        return KN_THOUSAND if th == 1 else f"{_kn_below100(th)} {KN_THOUSAND}"
    head = KN_THOUSAND_STEM if th == 1 else f"{_kn_below100(th)} {KN_THOUSAND_STEM}"
    return head + " " + _kn_below1000(r)


def digits_spoken(s: str, lang: str) -> str:
    table = TE_DIGITS if lang == "te-en" else KN_DIGITS if lang == "kn-en" else None
    return " ".join(table[int(ch)] if table else ch for ch in s if ch.isdigit())


MAX_WORDS = 99999


def number_words(n: int, lang: str) -> str:
    """1..99999 as native-script words; anything else is read digit by digit."""
    if lang in ("te-en", "kn-en") and 1 <= n <= MAX_WORDS:
        return _te_words(n) if lang == "te-en" else _kn_words(n)
    return digits_spoken(str(n), lang)


RUPEES = {"te-en": "రూపాయలు", "kn-en": "ರೂಪಾಯಿ", "en": "rupees"}
_REF = {"te-en": "ఎస్ డి డెమో", "kn-en": "ಎಸ್ ಡಿ ಡೆಮೊ", "en": "S D demo"}
_REF_RE = re.compile(r"SD-DEMO-(\d{4})", re.I)
_RUPEE_RE = re.compile(r"₹\s?(\d+)")
_NUM_RE = re.compile(r"\d+")
# A phone number is read digit by digit, never as "nine billion..."
_PHONE_RE = re.compile(r"(?<!\d)(\d{10})(?!\d)")
# "7:30" is a clock time: read the two parts separately with a short gap.
_TIME_RE = re.compile(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)")
_AM = {"te-en": "ఉదయం", "kn-en": "ಬೆಳಿಗ್ಗೆ", "en": "AM"}
_PM = {"te-en": "సాయంత్రం", "kn-en": "ಸಂಜೆ", "en": "PM"}
# "1.5 GB" is spoken "one point five", not "one, five"
_DEC_RE = re.compile(r"(\d+)\.(\d+)")
_POINT = {"te-en": "పాయింట్", "kn-en": "ಪಾಯಿಂಟ್", "en": "point"}


def fmt_num(x) -> str:
    """2.0 -> '2', 1.5 -> '1.5' - so the shown text never says '2.0 GB'."""
    try:
        f = float(x)
    except (TypeError, ValueError):
        return str(x)
    return str(int(f)) if abs(f - round(f)) < 1e-9 else f"{f:g}"


def speechify(text: str, lang: str) -> str:
    """Prepare reply text for TTS: account IDs and phone numbers digit by digit, rupee amounts and other
    numbers as native words, clock times as "<hour> <minutes>"."""
    t = _REF_RE.sub(lambda m: f"{_REF[lang]} {digits_spoken(m.group(1), lang)}", text)
    t = _PHONE_RE.sub(lambda m: digits_spoken(m.group(1), lang) if lang != "en" else " ".join(m.group(1)), t)
    if lang != "en":
        t = t.replace(" AM", " " + _AM[lang]).replace(" PM", " " + _PM[lang])
    t = _TIME_RE.sub(
        lambda m: (f"{number_words(int(m.group(1)), lang)} {number_words(int(m.group(2)), lang)}"
                   if int(m.group(2)) else number_words(int(m.group(1)), lang)), t)
    if lang == "en":
        t = _RUPEE_RE.sub(lambda m: f"{m.group(1)} rupees", t)
        return t.replace("₹", "")
    t = _RUPEE_RE.sub(lambda m: f"{number_words(int(m.group(1)), lang)} {RUPEES[lang]}", t)
    t = _DEC_RE.sub(lambda m: (f"{number_words(int(m.group(1)), lang)} {_POINT[lang]} "
                               + " ".join(digits_spoken(d, lang) for d in m.group(2))), t)
    return _NUM_RE.sub(lambda m: number_words(int(m.group(0)), lang), t)


# ----------------------------------------------------------------------------------------- parsing (STT -> number)
def _build_word_values():
    vals = {}
    for n in range(1, 100):
        vals[_te_below100(n)] = n
        vals[_kn_below100(n)] = n
    vals.update({"ఒక": 1, "అయిదు": 5, "పది": 10})
    # Kannada hundreds are single words (fused), both standalone and "stem" forms
    for h, stem in KN_HUND_STEM.items():
        vals[stem] = 100 * h
        vals[stem + _U] = 100 * h
    return vals


_WORD_VALUES = _build_word_values()
_TE_HUNDRED = {"వంద", "వందల", "వందలు", "నూరు", "నూట"}
_KN_HUNDRED_VALUES = {w: v for w, v in _WORD_VALUES.items() if v >= 100}
_THOUSAND_WORDS = {TE_THOUSAND, TE_THOUSANDS, TE_THOUSANDS_STEM, KN_THOUSAND, KN_THOUSAND_STEM,
                   "వెయ్యి", "వెయ్", "సహస్ర", "ಸಾವಿರಕ್ಕೆ", "vela", "velu", "veyyi", "saavira", "savira", "thousand"}


def parse_amount_words(tokens: list) -> Optional[int]:
    """Find a spoken amount of 100-99999 in Telugu/Kannada number words. Returns None if there isn't one.

    Only amounts >= 100 are returned, so a lone "రెండు" (two) stays an ordinal ("the second plan"), not an amount.
    """
    best = None
    i = 0
    n = len(tokens)
    while i < n:
        total, cur, seen_num, j = 0, 0, False, i
        while j < n:
            tok = tokens[j]
            if tok in _THOUSAND_WORDS:
                total = ((total + cur) or 1) * 1000
                cur, seen_num = 0, True
            elif tok in _TE_HUNDRED:
                total += (cur or 1) * 100
                cur, seen_num = 0, True
            elif tok in _KN_HUNDRED_VALUES:
                total += _KN_HUNDRED_VALUES[tok]
                cur, seen_num = 0, True
            elif tok in _WORD_VALUES and _WORD_VALUES[tok] < 100:
                cur += _WORD_VALUES[tok]
                seen_num = True
            else:
                break
            j += 1
        total += cur
        if seen_num and 100 <= total <= MAX_WORDS:
            best = total
            break
        i = max(j, i + 1)
    return best


def small_number(token: str) -> Optional[int]:
    """A single token as a number 1-12 (digits, or Telugu/Kannada/English words); used for 'three months'."""
    if token.isdigit():
        return int(token)
    v = _WORD_VALUES.get(token)
    if v and v <= 12:
        return v
    return {"one": 1, "two": 2, "three": 3, "oka": 1, "moodu": 3, "mudu": 3, "mooru": 3, "ondu": 1}.get(token)
