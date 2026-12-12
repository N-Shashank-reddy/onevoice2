"""Turns plan data into a spoken, shopkeeper-style explanation ("take this 3-month Telugu pack, it has these
channels; or if you want HD, take this one, and here's the price").

Everything said comes from plans.json: channel names, prices and the savings figure are looked up or computed, never
written by hand and never produced by an LLM. All plans are sample/demo data and the intro says so.
"""
from typing import Optional

from ..agent import copy
from . import dth_recharge as dth

_SCRIPT_KEY = {"te-en": "te", "kn-en": "kn", "en": "en"}
_REGION_EN = {"telugu": "Telugu", "kannada": "Kannada"}


def pack_phrase(plan: dict, lang: str) -> str:
    i = copy.idx(lang)
    key = "one_month" if plan["months"] == 1 else "n_months"
    return copy.PACK[key][i].format(m=plan["months"], hd=copy.HD_WORD[i] if plan["hd"] else "",
                                    Region=_REGION_EN.get(plan["region"], plan["region"].title()))


def channel_list(plan: dict, lang: str, limit: int = 4) -> str:
    k = _SCRIPT_KEY.get(lang, "en")
    return ", ".join(c.get(k) or c["en"] for c in plan["channels"][:limit])


def _save_text(plan: dict, lang: str) -> str:
    s = dth.saving_vs_monthly(plan)
    if not s:
        return ""
    return copy.PITCH["save"][copy.idx(lang)].format(full=plan["amount"] + s, s=s)


def _best_value(plans: list) -> Optional[dict]:
    regular = [p for p in plans if not p["hd"]]
    return max(regular, key=lambda p: p["months"], default=None)


def _best_hd(plans: list) -> Optional[dict]:
    hd = [p for p in plans if p["hd"]]
    return max(hd, key=lambda p: p["months"], default=None)


def plans_pitch(plans: list, lang: str, advice: str = "") -> str:
    """Value pack first, then the HD alternative, then the month-to-month options, then - when the advisor has
    one - an explicit "I suggest ..." sentence, then the question."""
    i = copy.idx(lang)
    lines = []
    v, h = _best_value(plans), _best_hd(plans)
    if v:
        lines.append(copy.PITCH["value"][i].format(pack=pack_phrase(v, lang), chs=channel_list(v, lang),
                                                   amt=v["amount"], save=_save_text(v, lang)))
    if h:
        lines.append(copy.PITCH["hd"][i].format(pack=pack_phrase(h, lang), chs=channel_list(h, lang), amt=h["amount"]))
    monthly = sorted((p for p in plans if p["months"] == 1), key=lambda p: p["amount"])
    if len(monthly) >= 2:
        lines.append(copy.PITCH["monthly"][i].format(a=monthly[0]["amount"], b=monthly[1]["amount"]))
    if advice:
        lines.append(advice)
    lines.append(copy.PITCH["ask_which"][i])
    return "\n".join(lines)


def selected_pitch(plan: dict, lang: str) -> str:
    i = copy.idx(lang)
    return copy.PITCH["selected"][i].format(pack=pack_phrase(plan, lang), chs=channel_list(plan, lang),
                                            days=plan["validity_days"], amt=plan["amount"], save=_save_text(plan, lang))


def amounts_read(plans: list) -> str:
    return ", ".join(f"₹{p['amount']}" for p in plans)
