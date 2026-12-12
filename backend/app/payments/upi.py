"""UPI intent URI builder + configuration gate. Never invents a VPA."""
import re
from urllib.parse import quote, urlencode

from ..config import Settings

VPA_RE = re.compile(r"^[A-Za-z0-9._-]{2,64}@[A-Za-z]{2,32}$")


def effective_mode(s: Settings):
    """Returns (mode, reason). Falls back to demo unless merchant config is complete AND acknowledged verified."""
    if s.payment_mode != "upi_intent":
        return "demo", None
    problems = []
    if not VPA_RE.match(s.upi_merchant_vpa or ""):
        problems.append("UPI_MERCHANT_VPA missing or malformed")
    if not s.upi_merchant_name:
        problems.append("UPI_MERCHANT_NAME missing")
    if not s.upi_merchant_verified:
        problems.append("UPI_MERCHANT_VERIFIED is not true (no authorised merchant/recharge setup acknowledged)")
    if problems:
        return "demo", "UPI mode requested but not usable: " + "; ".join(problems) + ". Running in demo mode."
    return "upi_intent", None


def build_upi_uri(vpa: str, name: str, amount: int, note: str) -> str:
    params = {"pa": vpa, "pn": name, "am": f"{amount:.2f}", "cu": "INR", "tn": note}
    return "upi://pay?" + urlencode(params, quote_via=quote)
