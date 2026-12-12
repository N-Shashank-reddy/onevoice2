"""Decides which of the four services a sentence is about, and recognises common out-of-scope requests.

Deterministic keyword rules over Telugu, Kannada and Latin-script code-mixed speech. The LLM adapter may also
return a service label, but this module is what runs when there is no LLM (the default path), and it is the one
that decides when we must *gently correct* the user instead of guessing.
"""
import re

SERVICE_PATTERNS = {
    # DTH / set-top box
    "dth": r"dth|d2h|set[\s-]?top|sun\s*direct|tata\s*play|dish\s*tv|టీవీ|డీటీహెచ్|డిష్|సన్\s*డైర|సెట్\s*టాప్"
           r"|ಟಿವಿ|ಡಿಟಿಎಚ್|ಡಿಶ್|ಸನ್\s*ಡೈರ|ಸೆಟ್\s*ಟಾಪ್",
    # Mobile / phone recharge
    "mobile": r"mobile|phone|sim\b|prepaid|data\s*pack|talktime|jio|airtel|\bvi\b|vodafone|idea|bsnl"
              r"|మొబైల్|ఫోన్|సిమ్|డేటా|జియో|ఎయిర్‌?టెల్|బీఎస్ఎన్ఎల్|రీఛార్జ్\s*ఫోన్"
              r"|ಮೊಬೈಲ್|ಫೋನ್|ಸಿಮ್|ಡೇಟಾ|ಜಿಯೋ|ಏರ್‌?ಟೆಲ್|ಬಿಎಸ್ಎನ್ಎಲ್",
    # Cinema
    "movie": r"movie|cinema|film|theat|show\s*time|showtime|multiplex|pushpa|kalki|kantara|kgf|hanuman"
             r"|సినిమా|మూవీ|షో|థియేటర్|చిత్రం"
             r"|ಸಿನಿಮಾ|ಮೂವಿ|ಶೋ|ಚಿತ್ರ|ಥಿಯೇಟರ್|ಚಿತ್ರಮಂದಿರ",
    # Intercity bus
    "bus": r"\bbus(es)?\b|travels?\b|sleeper|seater|rtc\b|బస్|ట్రావెల్|ప్రయాణ|స్లీపర్|ಬಸ್|ಟ್ರಾವೆಲ್|ಪ್ರಯಾಣ|ಸ್ಲೀಪರ್",
}

# Things people may well ask for that this prototype does NOT do. We name them back politely.
OUT_OF_SCOPE = {
    "electricity": r"electricity|current\s*bill|power\s*bill|bijli|కరెంట్|విద్యుత్|ಕರೆಂಟ್|ವಿದ್ಯುತ್",
    "train": r"train|irctc|railway|రైలు|ట్రైన్|ರೈಲು|ಟ್ರೈನ್",
    "flight": r"flight|aeroplane|airplane|విమాన|ఫ్లైట్|ವಿಮಾನ|ಫ್ಲೈಟ್",
    "gas": r"gas\s*(cylinder|booking|bill)|cylinder|సిలిండర్|గ్యాస్|ಸಿಲಿಂಡರ್|ಗ್ಯಾಸ್",
    "water": r"water\s*bill|నీటి\s*బిల్|ನೀರಿನ\s*ಬಿಲ್",
    "food": r"food\s*(order|delivery)|swiggy|zomato|భోజనం|ఫుడ్|ಊಟ|ಫುಡ್",
    "shopping": r"shopping|compare\s*product|order\s*online|షాపింగ్|ಶಾಪಿಂಗ್",
    "banking": r"bank\s*(balance|transfer)|money\s*transfer|బ్యాంక్|ಬ್ಯಾಂಕ್",
}

# A bare "recharge" or "ticket" could be two different services - ask instead of guessing.
AMBIGUOUS_RECHARGE = r"recharge|రీ[ఛచ]ార్|ರೀ[ಚಛ]ಾರ್"
AMBIGUOUS_TICKET = r"ticket|టికెట్|ಟಿಕೆಟ್"


def detect_service(text: str):
    """Returns a service key, or None when the sentence does not clearly name one of the four."""
    t = (text or "").lower()
    hits = [k for k, pat in SERVICE_PATTERNS.items() if re.search(pat, t)]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        # "mobile recharge" also matches nothing else; but e.g. "movie ticket by bus" - prefer the first mention.
        pos = {k: re.search(SERVICE_PATTERNS[k], t).start() for k in hits}
        return min(hits, key=lambda k: pos[k])
    return None


def detect_out_of_scope(text: str):
    t = (text or "").lower()
    for name, pat in OUT_OF_SCOPE.items():
        if re.search(pat, t):
            return name
    return None


def is_ambiguous(text: str) -> bool:
    """True for 'I want a recharge' / 'I need a ticket' with no service word - we should ask which one."""
    t = (text or "").lower()
    return bool(re.search(AMBIGUOUS_RECHARGE, t) or re.search(AMBIGUOUS_TICKET, t))


# Words that make a sentence a *request* for a service, not just a mention of one. Used so that an answer like
# "I watch OTT movies" inside the mobile flow does not get re-routed to movie booking.
ACTION_RE = (r"kavali|kaavali|beku|bekku|cheyyali|madabeku|book|ticket|recharge|want|need"
             r"|కావాలి|కావాల|చేయాలి|బుక్|టికెట్|రీఛార్జ్"
             r"|ಬೇಕು|ಮಾಡಬೇಕು|ಬುಕ್|ಟಿಕೆಟ್|ರೀಚಾರ್ಜ್")


def is_service_request(text: str) -> bool:
    return bool(re.search(ACTION_RE, (text or "").lower()))


def route(service_key: str):
    if service_key == "dth":
        from . import dth_recharge
        return dth_recharge
    if service_key == "mobile":
        from . import mobile_recharge
        return mobile_recharge
    if service_key == "movie":
        from . import movie_booking
        return movie_booking
    if service_key == "bus":
        from . import bus_booking
        return bus_booking
    return None


# Kept for backwards compatibility with v0.2.x callers/tests: "future service" == out of scope.
def detect_future_service(text: str):
    return detect_out_of_scope(text)
