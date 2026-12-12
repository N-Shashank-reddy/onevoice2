"""The four services OneVoice can actually do, as the UI shows them.

Presentation only: names in the three languages, an accent colour, an icon key and the step labels used by the
progress indicator. Nothing here decides a price. Wording tuples are (Telugu, Kannada, English), like copy.py.
"""

SERVICE_KEYS = ("dth", "mobile", "movie", "bus")

NAMES = {
    "dth": ("డీటీహెచ్ రీఛార్జ్", "ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜ್", "DTH recharge"),
    "mobile": ("మొబైల్ రీఛార్జ్", "ಮೊಬೈಲ್ ರೀಚಾರ್ಜ್", "Mobile recharge"),
    "movie": ("సినిమా టికెట్", "ಸಿನಿಮಾ ಟಿಕೆಟ್", "Movie ticket"),
    "bus": ("బస్ టికెట్", "ಬಸ್ ಟಿಕೆಟ್", "Bus ticket"),
}

TAGLINES = {
    "dth": ("టీవీ ప్యాక్ రీఛార్జ్ చేయండి", "ಟಿವಿ ಪ್ಯಾಕ್ ರೀಚಾರ್ಜ್ ಮಾಡಿ", "Recharge your TV pack"),
    "mobile": ("ఫోన్ రీఛార్జ్ – డేటా, కాల్స్", "ಫೋನ್ ರೀಚಾರ್ಜ್ – ಡೇಟಾ, ಕಾಲ್ಸ್", "Phone packs - data and calls"),
    "movie": ("షో టైమ్ చూసి టికెట్", "ಶೋ ಸಮಯ ನೋಡಿ ಟಿಕೆಟ್", "Find a showtime"),
    "bus": ("ఊరికి బస్ టికెట్", "ಊರಿಗೆ ಬಸ್ ಟಿಕೆಟ್", "Intercity bus seats"),
}

# Accent colour per service (also used by the frontend for the card + header tint).
ACCENT = {"dth": "#0d6e6e", "mobile": "#2a5bd7", "movie": "#b4304f", "bus": "#b45309"}
ICON = {"dth": "dish", "mobile": "phone", "movie": "ticket", "bus": "bus"}

# Progress indicator: Service -> Details -> Choose -> Confirm -> Pay
STEPS = (
    ("సేవ", "ಸೇವೆ", "Service"),
    ("వివరాలు", "ವಿವರಗಳು", "Details"),
    ("ఎంపిక", "ಆಯ್ಕೆ", "Choose"),
    ("ధృవీకరణ", "ದೃಢೀಕರಣ", "Confirm"),
    ("చెల్లింపు", "ಪಾವತಿ", "Pay"),
)


def cards(lang_index: int) -> list:
    """The four service cards for the home screen."""
    return [
        {
            "key": k,
            "name": NAMES[k][lang_index],
            "name_en": NAMES[k][2],
            "tagline": TAGLINES[k][lang_index],
            "accent": ACCENT[k],
            "icon": ICON[k],
        }
        for k in SERVICE_KEYS
    ]


def steps(lang_index: int) -> list:
    return [s[lang_index] for s in STEPS]


def name(service_key: str, lang_index: int) -> str:
    return NAMES.get(service_key, NAMES["dth"])[lang_index]
