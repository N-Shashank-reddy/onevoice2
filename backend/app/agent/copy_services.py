"""User-facing wording for the multi-service layer: the service chooser, the gentle correction, and the
mobile / movie / bus flows. Same rules as copy.py - every entry is a (Telugu, Kannada, English) tuple, Telugu and
Kannada in native script, numbers written as digits so `numbers.speechify()` can turn them into spoken words.

NOTE FOR REVIEWERS: this copy was written by an AI model. Have a native Telugu speaker and a native Kannada
speaker read it aloud before any public demo.
"""
from .copy import idx

COMMON = {
    "greet_lang": (
        "నమస్తే అండి! నేను వన్ వాయిస్. మీకు ఏ సేవ కావాలో చెప్పండి, లేదా కింద ఉన్న కార్డ్ నొక్కండి.",
        "ನಮಸ್ಕಾರ! ನಾನು ಒನ್ ವಾಯ್ಸ್. ನಿಮಗೆ ಯಾವ ಸೇವೆ ಬೇಕು ಹೇಳಿ, ಅಥವಾ ಕೆಳಗಿನ ಕಾರ್ಡ್ ಒತ್ತಿ.",
        "Hello! I'm OneVoice. Tell me what you need, or tap one of the cards below."),
    "choose_service": (
        "నేను ఈ నాలుగు పనులు చేయగలను అండి: మొబైల్ రీఛార్జ్, డీటీహెచ్ రీఛార్జ్, సినిమా టికెట్, బస్ టికెట్. ఏది కావాలి?",
        "ನಾನು ಈ ನಾಲ್ಕು ಕೆಲಸ ಮಾಡಬಲ್ಲೆ: ಮೊಬೈಲ್ ರೀಚಾರ್ಜ್, ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜ್, ಸಿನಿಮಾ ಟಿಕೆಟ್, ಬಸ್ ಟಿಕೆಟ್. ಯಾವುದು ಬೇಕು?",
        "I can do these four things: mobile recharge, DTH recharge, movie tickets and bus tickets. Which one?"),
    "out_of_scope": (
        "క్షమించండి అండి, {svc} ఇప్పుడు నేను చేయలేను. కానీ ఈ నాలుగు చేయగలను: మొబైల్ రీఛార్జ్, డీటీహెచ్ రీఛార్జ్, సినిమా టికెట్, బస్ టికెట్. ఏది కావాలి?",
        "ಕ್ಷಮಿಸಿ, {svc} ಈಗ ನಾನು ಮಾಡಲು ಆಗುವುದಿಲ್ಲ. ಆದರೆ ಈ ನಾಲ್ಕು ಮಾಡಬಲ್ಲೆ: ಮೊಬೈಲ್ ರೀಚಾರ್ಜ್, ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜ್, ಸಿನಿಮಾ ಟಿಕೆಟ್, ಬಸ್ ಟಿಕೆಟ್. ಯಾವುದು ಬೇಕು?",
        "Sorry, I can't do {svc} yet. But I can do these four: mobile recharge, DTH recharge, movie tickets and bus tickets. Which one?"),
    "not_understood": (
        "క్షమించండి అండి, సరిగ్గా వినిపించలేదు. మళ్ళీ చెప్పగలరా? లేదా కింద ఉన్న నాలుగు కార్డ్‌లలో ఒకటి నొక్కండి.",
        "ಕ್ಷಮಿಸಿ, ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಮತ್ತೊಮ್ಮೆ ಹೇಳುತ್ತೀರಾ? ಅಥವಾ ಕೆಳಗಿನ ನಾಲ್ಕು ಕಾರ್ಡ್‌ಗಳಲ್ಲಿ ಒಂದನ್ನು ಒತ್ತಿ.",
        "Sorry, I didn't catch that. Could you say it again? Or tap one of the four cards below."),
    "which_recharge": (
        "ఫోన్ రీఛార్జా, లేక టీవీ డీటీహెచ్ రీఛార్జా అండి?",
        "ಫೋನ್ ರೀಚಾರ್ಜೋ, ಅಥವಾ ಟಿವಿ ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜೋ?",
        "A phone recharge, or a TV (DTH) recharge?"),
    "which_ticket": (
        "సినిమా టికెటా, లేక బస్ టికెటా అండి?",
        "ಸಿನಿಮಾ ಟಿಕೆಟೋ, ಅಥವಾ ಬಸ್ ಟಿಕೆಟೋ?",
        "A movie ticket, or a bus ticket?"),
    "switched": (
        "సరే అండి, {svc} చూద్దాం.",
        "ಸರಿ, {svc} ನೋಡೋಣ.",
        "Sure, let's do {svc}."),
    "suggest_lead": (
        "నా సలహా ఏంటంటే – ",
        "ನನ್ನ ಸಲಹೆ ಏನೆಂದರೆ – ",
        "Here's what I'd suggest: "),
    "ask_which": ("మీకు ఏది కావాలి అండి?", "ನಿಮಗೆ ಯಾವುದು ಬೇಕು?", "Which one would you like?"),
    "take_best": (
        "అవును, మీరు చెప్పిందే తీసుకుంటాను",
        "ಹೌದು, ನೀವು ಹೇಳಿದ್ದೇ ತೆಗೆದುಕೊಳ್ಳುತ್ತೇನೆ",
        "Yes, I'll take the one you suggested"),
    "which_better": (
        "ఏది మంచిది?",
        "ಯಾವುದು ಒಳ್ಳೆಯದು?",
        "Which is better?"),
    "sample_data": (
        "ఇవి శాంపిల్ డెమో వివరాలు, నిజమైన లైవ్ ధరలు కావు.",
        "ಇವು ಮಾದರಿ ಡೆಮೊ ವಿವರಗಳು, ನಿಜವಾದ ಲೈವ್ ಬೆಲೆಗಳಲ್ಲ.",
        "These are sample demo details, not live prices."),
    "live_data": (
        "ఇవి లైవ్ వివరాలు, {as_of} నాటివి.",
        "ಇವು ಲೈವ್ ವಿವರಗಳು, {as_of} ರ ಪ್ರಕಾರ.",
        "These are live details, as of {as_of}."),
    "no_match": (
        "ఆ వివరాలతో ఏమీ దొరకలేదు అండి. ఇవి ఉన్నాయి: {opts}. వీటిలో ఒకటి చెప్పండి.",
        "ಆ ವಿವರಗಳಿಗೆ ಏನೂ ಸಿಗಲಿಲ್ಲ. ಇವು ಇವೆ: {opts}. ಇವುಗಳಲ್ಲಿ ಒಂದನ್ನು ಹೇಳಿ.",
        "I couldn't find anything for that. Available: {opts}. Please pick one of these."),
    "changed": (
        "సరే అండి, మార్చాను.",
        "ಸರಿ, ಬದಲಾಯಿಸಿದ್ದೇನೆ.",
        "Okay, I've changed that."),
    "go_back": (
        "సరే అండి, వెనక్కి వెళ్దాం.",
        "ಸರಿ, ಹಿಂದಕ್ಕೆ ಹೋಗೋಣ.",
        "Okay, let's go back."),
    "readback": (
        "ఒకసారి చూడండి అండి: {what}. మొత్తం ₹{amt}. {mode} సరే అంటే 'అవును' అనండి, లేదా కన్ఫర్మ్ బటన్ నొక్కండి.",
        "ಒಮ್ಮೆ ನೋಡಿ: {what}. ಒಟ್ಟು ₹{amt}. {mode} ಸರಿ ಎಂದಾದರೆ 'ಹೌದು' ಎನ್ನಿ, ಅಥವಾ ಕನ್ಫರ್ಮ್ ಬಟನ್ ಒತ್ತಿ.",
        "Please check: {what}. Total ₹{amt}. {mode} Say 'yes' if that's right, or tap Confirm."),
    "ask_continue": (
        "₹{amt} తో కొనసాగించమంటారా అండి? 'అవును' లేదా 'వద్దు' అని చెప్పండి.",
        "₹{amt} ನೊಂದಿಗೆ ಮುಂದುವರಿಸಬೇಕೇ? 'ಹೌದು' ಅಥವಾ 'ಬೇಡ' ಎಂದು ಹೇಳಿ.",
        "Shall I continue with ₹{amt}? Say 'yes' or 'no'."),
    "handoff_note": (
        "ఇది డెమో మాత్రమే అండి - నిజమైన టికెట్ బుక్ కాదు, నిజమైన రీఛార్జ్ జరగదు.",
        "ಇದು ಡೆಮೊ ಮಾತ್ರ - ನಿಜವಾದ ಟಿಕೆಟ್ ಬುಕ್ ಆಗುವುದಿಲ್ಲ, ನಿಜವಾದ ರೀಚಾರ್ಜ್ ಆಗುವುದಿಲ್ಲ.",
        "This is a demo only - no real ticket is booked and no real recharge happens."),
}

OUT_OF_SCOPE_NAMES = {
    "electricity": ("కరెంట్ బిల్", "ವಿದ್ಯುತ್ ಬಿಲ್", "electricity bills"),
    "train": ("రైలు టికెట్", "ರೈಲು ಟಿಕೆಟ್", "train tickets"),
    "flight": ("విమాన టికెట్", "ವಿಮಾನ ಟಿಕೆಟ್", "flight tickets"),
    "gas": ("గ్యాస్ సిలిండర్", "ಗ್ಯಾಸ್ ಸಿಲಿಂಡರ್", "gas cylinder booking"),
    "water": ("నీటి బిల్", "ನೀರಿನ ಬಿಲ್", "water bills"),
    "food": ("ఫుడ్ ఆర్డర్", "ಫುಡ್ ಆರ್ಡರ್", "food orders"),
    "shopping": ("షాపింగ్", "ಶಾಪಿಂಗ್", "shopping"),
    "banking": ("బ్యాంక్ పని", "ಬ್ಯಾಂಕ್ ಕೆಲಸ", "banking"),
}

# --------------------------------------------------------------------------------------------- mobile recharge
MOBILE = {
    "ask_phone": (
        "ఏ నంబర్‌కి రీఛార్జ్ చేయాలి అండి? పది అంకెల నంబర్ చెప్పండి, లేదా 'డెమో నంబర్' అనండి.",
        "ಯಾವ ನಂಬರ್‌ಗೆ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು? ಹತ್ತು ಅಂಕಿಯ ನಂಬರ್ ಹೇಳಿ, ಅಥವಾ 'ಡೆಮೊ ನಂಬರ್' ಎನ್ನಿ.",
        "Which number should I recharge? Say the 10-digit number, or say 'demo number'."),
    "ask_operator": (
        "ఆ నంబర్ ఏ నెట్‌వర్క్ అండి?",
        "ಆ ನಂಬರ್ ಯಾವ ನೆಟ್‌ವರ್ಕ್?",
        "Which network is that number on?"),
    "ask_usage": (
        "మీరు ఫోన్ ఎక్కువగా దేనికి వాడతారు అండి - డేటా ఎక్కువా, కాల్స్ ఎక్కువా, లేక ఓటీటీ సినిమాలు చూస్తారా?",
        "ನೀವು ಫೋನ್ ಹೆಚ್ಚಾಗಿ ಯಾವುದಕ್ಕೆ ಬಳಸುತ್ತೀರಿ - ಡೇಟಾ ಹೆಚ್ಚೋ, ಕಾಲ್ಸ್ ಹೆಚ್ಚೋ, ಅಥವಾ ಒಟಿಟಿ ಸಿನಿಮಾ ನೋಡುತ್ತೀರಾ?",
        "What do you use the phone for most - lots of data, mostly calls, or OTT and movies?"),
    "ask_duration": (
        "ఎన్ని రోజులకి కావాలి అండి - ఒక నెలా, రెండు మూడు నెలలా, లేక ఏడాదికా?",
        "ಎಷ್ಟು ದಿನಕ್ಕೆ ಬೇಕು - ಒಂದು ತಿಂಗಳೋ, ಎರಡು ಮೂರು ತಿಂಗಳೋ, ಅಥವಾ ವರ್ಷಕ್ಕೋ?",
        "For how long - one month, two or three months, or a whole year?"),
    "line_per_day": ("రోజుకి {d} జీబీ, {v} రోజులు", "ದಿನಕ್ಕೆ {d} ಜಿಬಿ, {v} ದಿನಗಳು", "{d} GB/day for {v} days"),
    "line_total": ("మొత్తం {t} జీబీ, {v} రోజులు", "ಒಟ್ಟು {t} ಜಿಬಿ, {v} ದಿನಗಳು", "{t} GB total for {v} days"),
    "line_calls": ("అన్‌లిమిటెడ్ కాల్స్, రోజుకి {sms} ఎస్ఎంఎస్", "ಅನ್‌ಲಿಮಿಟೆಡ್ ಕಾಲ್ಸ್, ದಿನಕ್ಕೆ {sms} ಎಸ್ಎಂಎಸ್", "Unlimited calls, {sms} SMS a day"),
    "line_cpd": ("రోజుకి ₹{c}", "ದಿನಕ್ಕೆ ₹{c}", "₹{c} a day"),
    "pitch_lead": (
        "{op} నంబర్‌కి ఇవి మంచి ప్యాక్‌లు అండి.",
        "{op} ನಂಬರ್‌ಗೆ ಇವು ಒಳ್ಳೆಯ ಪ್ಯಾಕ್‌ಗಳು.",
        "Here are the good packs on {op}."),
    "pick_data": (
        "₹{amt} ప్యాక్ తీసుకోండి. రోజుకి {d} జీబీ డేటా, {v} రోజులు, అన్‌లిమిటెడ్ కాల్స్. రోజు ఖర్చు ₹{c} మాత్రమే.",
        "₹{amt} ಪ್ಯಾಕ್ ತೆಗೆದುಕೊಳ್ಳಿ. ದಿನಕ್ಕೆ {d} ಜಿಬಿ ಡೇಟಾ, {v} ದಿನಗಳು, ಅನ್‌ಲಿಮಿಟೆಡ್ ಕಾಲ್ಸ್. ದಿನದ ಖರ್ಚು ₹{c} ಮಾತ್ರ.",
        "Take the ₹{amt} pack: {d} GB a day for {v} days with unlimited calls - just ₹{c} a day."),
    "pick_total": (
        "₹{amt} ప్యాక్ తీసుకోండి. {v} రోజులు, మొత్తం {t} జీబీ డేటా, అన్‌లిమిటెడ్ కాల్స్. రోజు ఖర్చు ₹{c} మాత్రమే.",
        "₹{amt} ಪ್ಯಾಕ್ ತೆಗೆದುಕೊಳ್ಳಿ. {v} ದಿನ, ಒಟ್ಟು {t} ಜಿಬಿ ಡೇಟಾ, ಅನ್‌ಲಿಮಿಟೆಡ್ ಕಾಲ್ಸ್. ದಿನದ ಖರ್ಚು ₹{c} ಮಾತ್ರ.",
        "Take the ₹{amt} pack: {v} days with unlimited calls and {t} GB of data in all - just ₹{c} a day."),
    "why_data": (
        "మీరు డేటా ఎక్కువ వాడతారు కాబట్టి ఇదే సరైనది - రోజుకి {d} జీబీ వస్తుంది.",
        "ನೀವು ಡೇಟಾ ಹೆಚ್ಚು ಬಳಸುತ್ತೀರಿ ಆದ್ದರಿಂದ ಇದೇ ಸರಿ - ದಿನಕ್ಕೆ {d} ಜಿಬಿ ಸಿಗುತ್ತದೆ.",
        "You use a lot of data, so this is the right one - you get {d} GB every day."),
    "why_calls": (
        "మీరు ఎక్కువగా కాల్స్ చేస్తారు కాబట్టి ఇది చాలు - కాల్స్ అన్‌లిమిటెడ్, రోజు ఖర్చు ₹{c} మాత్రమే.",
        "ನೀವು ಹೆಚ್ಚಾಗಿ ಕಾಲ್ ಮಾಡುತ್ತೀರಿ ಆದ್ದರಿಂದ ಇದು ಸಾಕು - ಕಾಲ್ಸ್ ಅನ್‌ಲಿಮಿಟೆಡ್, ದಿನದ ಖರ್ಚು ₹{c} ಮಾತ್ರ.",
        "You mostly make calls, so this is enough - calls are unlimited and it's only ₹{c} a day."),
    "why_ott": (
        "ఇందులో {ott} కూడా కలిసి వస్తుంది, అందుకే ఓటీటీ చూసేవాళ్ళకి ఇదే మంచిది.",
        "ಇದರಲ್ಲಿ {ott} ಸಹ ಸೇರಿ ಬರುತ್ತದೆ, ಅದಕ್ಕೇ ಒಟಿಟಿ ನೋಡುವವರಿಗೆ ಇದೇ ಒಳ್ಳೆಯದು.",
        "It also includes {ott}, which makes it the best one if you watch OTT."),
    "why_cheaper": (
        " ₹{other} ప్యాక్‌తో పోలిస్తే రోజుకి ₹{diff} తక్కువ.",
        " ₹{other} ಪ್ಯಾಕ್‌ಗೆ ಹೋಲಿಸಿದರೆ ದಿನಕ್ಕೆ ₹{diff} ಕಡಿಮೆ.",
        " Compared with the ₹{other} pack it's ₹{diff} less per day."),
    "why_longer": (
        " ఒక నెల ప్యాక్ మళ్ళీ మళ్ళీ వేయించుకునే బదులు ఇది {v} రోజులు వస్తుంది, మొత్తం ₹{save} ఆదా.",
        " ಒಂದು ತಿಂಗಳ ಪ್ಯಾಕ್ ಮತ್ತೆ ಮತ್ತೆ ಹಾಕಿಸುವ ಬದಲು ಇದು {v} ದಿನ ಬರುತ್ತದೆ, ಒಟ್ಟು ₹{save} ಉಳಿತಾಯ.",
        " Instead of recharging month after month this lasts {v} days and saves ₹{save} overall."),
    "selected": (
        "మంచి ఎంపిక అండి! {op} ₹{amt} ప్యాక్ - {line}, {cpd}. కొనసాగించమంటారా?",
        "ಒಳ್ಳೆಯ ಆಯ್ಕೆ! {op} ₹{amt} ಪ್ಯಾಕ್ - {line}, {cpd}. ಮುಂದುವರಿಸಬೇಕೇ?",
        "Good choice! The {op} ₹{amt} pack - {line}, {cpd}. Shall I continue?"),
    "readback_what": (
        "{op} ప్రీపెయిడ్ రీఛార్జ్, నంబర్ {num}, {line}",
        "{op} ಪ್ರಿಪೇಯ್ಡ್ ರೀಚಾರ್ಜ್, ನಂಬರ್ {num}, {line}",
        "{op} prepaid recharge for {num}, {line}"),
    "demo_number": ("డెమో నంబర్", "ಡೆಮೊ ನಂಬರ್", "demo number"),
    "bad_number": (
        "పది అంకెల మొబైల్ నంబర్ కావాలి అండి. మళ్ళీ చెప్పండి, లేదా 'డెమో నంబర్' అనండి.",
        "ಹತ್ತು ಅಂಕಿಯ ಮೊಬೈಲ್ ನಂಬರ್ ಬೇಕು. ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಅಥವಾ 'ಡೆಮೊ ನಂಬರ್' ಎನ್ನಿ.",
        "I need a 10-digit mobile number. Please say it again, or say 'demo number'."),
    "usage_data": ("డేటా ఎక్కువ", "ಡೇಟಾ ಹೆಚ್ಚು", "Mostly data"),
    "usage_calls": ("కాల్స్ ఎక్కువ", "ಕಾಲ್ಸ್ ಹೆಚ್ಚು", "Mostly calls"),
    "usage_ott": ("ఓటీటీ సినిమాలు", "ಒಟಿಟಿ ಸಿನಿಮಾ", "OTT and movies"),
    "dur_short": ("ఒక నెల", "ಒಂದು ತಿಂಗಳು", "One month"),
    "dur_medium": ("రెండు మూడు నెలలు", "ಎರಡು ಮೂರು ತಿಂಗಳು", "Two or three months"),
    "dur_year": ("ఏడాది", "ಒಂದು ವರ್ಷ", "A year"),
}

# --------------------------------------------------------------------------------------------- movie booking
MOVIE = {
    "ask_city": (
        "ఏ ఊళ్ళో సినిమా చూడాలి అండి?",
        "ಯಾವ ಊರಿನಲ್ಲಿ ಸಿನಿಮಾ ನೋಡಬೇಕು?",
        "Which city are you watching in?"),
    "ask_movie": (
        "{city} లో ఇవి ఆడుతున్నాయి అండి. ఏ సినిమా చూద్దామనుకుంటున్నారు?",
        "{city} ನಲ್ಲಿ ಇವು ಓಡುತ್ತಿವೆ. ಯಾವ ಸಿನಿಮಾ ನೋಡೋಣ?",
        "These are showing in {city}. Which film would you like?"),
    "ask_when": (
        "ఏ టైం బాగుంటుంది అండి - ఉదయం, మధ్యాహ్నం, సాయంత్రం, లేక రాత్రి?",
        "ಯಾವ ಸಮಯ ಒಳ್ಳೆಯದು - ಬೆಳಿಗ್ಗೆ, ಮಧ್ಯಾಹ್ನ, ಸಂಜೆ, ಅಥವಾ ರಾತ್ರಿ?",
        "What time suits you - morning, afternoon, evening or night?"),
    "line_show": (
        "{time} – {theatre}, {fmt}, ₹{price}",
        "{time} – {theatre}, {fmt}, ₹{price}",
        "{time} - {theatre}, {fmt}, ₹{price}"),
    "line_seats": ("{n} సీట్లు ఖాళీ", "{n} ಸೀಟುಗಳು ಖಾಲಿ", "{n} seats free"),
    "pitch_lead": (
        "{movie} కి {city} లో ఈ షోలు ఉన్నాయి అండి.",
        "{movie} ಗೆ {city} ನಲ್ಲಿ ಈ ಶೋಗಳು ಇವೆ.",
        "Here are the shows for {movie} in {city}."),
    "pick_show": (
        "{time} షో తీసుకోండి - {theatre}, {fmt}, టికెట్ ₹{price}.",
        "{time} ಶೋ ತೆಗೆದುಕೊಳ್ಳಿ - {theatre}, {fmt}, ಟಿಕೆಟ್ ₹{price}.",
        "Take the {time} show at {theatre}, {fmt}, ₹{price} a ticket."),
    "why_price": (
        "అదే టైంలో ఉన్న వేరే షో కంటే ₹{diff} తక్కువ, అదే సినిమా.",
        "ಅದೇ ಸಮಯದ ಬೇರೆ ಶೋಗಿಂತ ₹{diff} ಕಡಿಮೆ, ಅದೇ ಸಿನಿಮಾ.",
        "It's ₹{diff} cheaper than the other show at the same time, for the same film."),
    "why_seats": (
        "ఇంకా {n} సీట్లు ఖాళీగా ఉన్నాయి, కాబట్టి కలిసి కూర్చోవచ్చు.",
        "ಇನ್ನೂ {n} ಸೀಟುಗಳು ಖಾಲಿ ಇವೆ, ಹಾಗಾಗಿ ಒಟ್ಟಿಗೆ ಕೂರಬಹುದು.",
        "There are still {n} seats free, so you can sit together."),
    "why_time": (
        "మీరు అడిగిన {when} టైంకి ఇదే సరిపోతుంది.",
        "ನೀವು ಕೇಳಿದ {when} ಸಮಯಕ್ಕೆ ಇದೇ ಸರಿಹೊಂದುತ್ತದೆ.",
        "It fits the {when} slot you asked for."),
    "why_format": (
        " {fmt} లో చూడాలంటే ₹{imax} పెట్టాలి, అది ₹{diff} ఎక్కువ.",
        " {fmt} ನಲ್ಲಿ ನೋಡಬೇಕೆಂದರೆ ₹{imax} ಕೊಡಬೇಕು, ಅದು ₹{diff} ಹೆಚ್ಚು.",
        " The {fmt} show costs ₹{imax}, which is ₹{diff} more."),
    "selected": (
        "సరే అండి! {movie} – {time}, {theatre}, {fmt}. {tickets} టికెట్లకి మొత్తం ₹{amt}. కొనసాగించమంటారా?",
        "ಸರಿ! {movie} – {time}, {theatre}, {fmt}. {tickets} ಟಿಕೆಟ್‌ಗೆ ಒಟ್ಟು ₹{amt}. ಮುಂದುವರಿಸಬೇಕೇ?",
        "Right! {movie} - {time} at {theatre}, {fmt}. {tickets} tickets, ₹{amt} in total. Shall I continue?"),
    "readback_what": (
        "{movie}, {time}, {theatre}, {fmt}, {tickets} టికెట్లు",
        "{movie}, {time}, {theatre}, {fmt}, {tickets} ಟಿಕೆಟ್",
        "{movie}, {time}, {theatre}, {fmt}, {tickets} tickets"),
    "ask_tickets": (
        "ఎన్ని టికెట్లు కావాలి అండి?",
        "ಎಷ್ಟು ಟಿಕೆಟ್ ಬೇಕು?",
        "How many tickets would you like?"),
    "when_morning": ("ఉదయం", "ಬೆಳಿಗ್ಗೆ", "Morning"),
    "when_afternoon": ("మధ్యాహ్నం", "ಮಧ್ಯಾಹ್ನ", "Afternoon"),
    "when_evening": ("సాయంత్రం", "ಸಂಜೆ", "Evening"),
    "when_night": ("రాత్రి", "ರಾತ್ರಿ", "Night"),
    "when_any": ("ఏ టైమైనా", "ಯಾವ ಸಮಯವಾದರೂ", "any time"),
    "no_shows_when": (
        "ఆ టైంకి షో లేదు అండి. ఉన్న షోలు ఇవి: {opts}.",
        "ಆ ಸಮಯಕ್ಕೆ ಶೋ ಇಲ್ಲ. ಇರುವ ಶೋಗಳು ಇವು: {opts}.",
        "There's no show at that time. These are available: {opts}."),
    "booking_note": (
        "ఇది డెమో టికెట్ అండి - నిజమైన సీటు బుక్ కాదు. నిజంగా బుక్ చేయాలంటే థియేటర్ యాప్‌లో చేయాలి.",
        "ಇದು ಡೆಮೊ ಟಿಕೆಟ್ - ನಿಜವಾದ ಸೀಟು ಬುಕ್ ಆಗುವುದಿಲ್ಲ. ನಿಜವಾಗಿ ಬುಕ್ ಮಾಡಲು ಥಿಯೇಟರ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ಮಾಡಬೇಕು.",
        "This is a demo ticket - no real seat is held. To book for real, use the cinema's own app."),
}

# --------------------------------------------------------------------------------------------- bus booking
BUS = {
    "ask_from": (
        "ఏ ఊరి నుంచి బయలుదేరుతున్నారు అండి?",
        "ಯಾವ ಊರಿನಿಂದ ಹೊರಡುತ್ತೀರಿ?",
        "Which city are you starting from?"),
    "ask_to": (
        "{frm} నుంచి ఎక్కడికి వెళ్ళాలి అండి?",
        "{frm} ಇಂದ ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?",
        "Where are you going from {frm}?"),
    "ask_date": (
        "ఎప్పుడు ప్రయాణం అండి - ఈ రోజా, రేపా, లేక ఎల్లుండా?",
        "ಯಾವಾಗ ಪ್ರಯಾಣ - ಇಂದೋ, ನಾಳೆಯೋ, ಅಥವಾ ನಾಡಿದ್ದೋ?",
        "When do you travel - today, tomorrow, or the day after?"),
    "ask_comfort": (
        "ఏసీ బస్ కావాలా, లేక సాధారణ బస్ చాలా? పడుకునే స్లీపర్ కావాలా, కూర్చునే సీటు చాలా?",
        "ಎಸಿ ಬಸ್ ಬೇಕೋ, ಅಥವಾ ಸಾಮಾನ್ಯ ಬಸ್ ಸಾಕೋ? ಮಲಗುವ ಸ್ಲೀಪರ್ ಬೇಕೋ, ಕೂರುವ ಸೀಟು ಸಾಕೋ?",
        "Would you like an AC bus or is non-AC fine? Sleeper berth, or a seat?"),
    "line_bus": (
        "{dep} బయలుదేరి {arr} కి చేరుతుంది, {hrs}, ₹{fare}",
        "{dep} ಹೊರಟು {arr} ಕ್ಕೆ ತಲುಪುತ್ತದೆ, {hrs}, ₹{fare}",
        "Leaves {dep}, arrives {arr}, {hrs}, ₹{fare}"),
    "line_type_ac_sleeper": ("ఏసీ స్లీపర్", "ಎಸಿ ಸ್ಲೀಪರ್", "AC sleeper"),
    "line_type_ac_seater": ("ఏసీ సీటర్", "ಎಸಿ ಸೀಟರ್", "AC seater"),
    "line_type_nonac_sleeper": ("నాన్ ఏసీ స్లీపర్", "ನಾನ್ ಎಸಿ ಸ್ಲೀಪರ್", "Non-AC sleeper"),
    "line_type_nonac_seater": ("నాన్ ఏసీ సీటర్", "ನಾನ್ ಎಸಿ ಸೀಟರ್", "Non-AC seater"),
    "hours": ("{h} గంటల ప్రయాణం", "{h} ಗಂಟೆ ಪ್ರಯಾಣ", "{h} hours"),
    "hours_min": ("{h} గంటల {m} నిమిషాల ప్రయాణం", "{h} ಗಂಟೆ {m} ನಿಮಿಷ ಪ್ರಯಾಣ", "{h}h {m}m"),
    "line_rating": ("రేటింగ్ {r}, {n} సీట్లు ఖాళీ", "ರೇಟಿಂಗ್ {r}, {n} ಸೀಟುಗಳು ಖಾಲಿ", "Rated {r}, {n} seats free"),
    "pitch_lead": (
        "{frm} నుంచి {to} కి {date} ఇవి ఉన్నాయి అండి.",
        "{frm} ಇಂದ {to} ಗೆ {date} ಇವು ಇವೆ.",
        "Here's what runs from {frm} to {to} {date}."),
    "pick_bus": (
        "{op} బస్ తీసుకోండి - {type}, {dep} కి బయలుదేరుతుంది, ₹{fare}.",
        "{op} ಬಸ್ ತೆಗೆದುಕೊಳ್ಳಿ - {type}, {dep} ಕ್ಕೆ ಹೊರಡುತ್ತದೆ, ₹{fare}.",
        "Take the {op} bus - {type}, leaves at {dep}, ₹{fare}."),
    "why_cheap": (
        "ఈ రూట్‌లో ఇదే తక్కువ ధర అండి, {hrs}.",
        "ಈ ಮಾರ್ಗದಲ್ಲಿ ಇದೇ ಕಡಿಮೆ ಬೆಲೆ, {hrs}.",
        "It's the lowest fare on this route, {hrs}."),
    "why_value": (
        "వేగంగా వెళ్ళే బస్ కంటే ₹{diff} తక్కువ, కేవలం {late} నిమిషాలు ఆలస్యం.",
        "ವೇಗವಾಗಿ ಹೋಗುವ ಬಸ್‌ಗಿಂತ ₹{diff} ಕಡಿಮೆ, ಕೇವಲ {late} ನಿಮಿಷ ತಡ.",
        "It's ₹{diff} cheaper than the fastest bus and only {late} minutes slower."),
    "why_rating": (
        " ప్రయాణికుల రేటింగ్ {r}, ఈ రూట్‌లో మంచిది.",
        " ಪ್ರಯಾಣಿಕರ ರೇಟಿಂಗ್ {r}, ಈ ಮಾರ್ಗದಲ್ಲಿ ಒಳ್ಳೆಯದು.",
        " Passenger rating {r}, among the best on this route."),
    "why_fast": (
        "ఈ రూట్‌లో ఇదే వేగం - {hrs}లో చేరుతుంది.",
        "ಈ ಮಾರ್ಗದಲ್ಲಿ ಇದೇ ವೇಗ - {hrs}ಯಲ್ಲಿ ತಲುಪುತ್ತದೆ.",
        "It's the quickest on this route - {hrs}."),
    "why_comfort": (
        " మీరు అడిగినట్టు {type} బస్సే.",
        " ನೀವು ಕೇಳಿದಂತೆ {type} ಬಸ್ಸೇ.",
        " It's the {type} you asked for."),
    "selected": (
        "సరే అండి! {op}, {type}, {dep} కి బయలుదేరుతుంది. సీట్లు {seats}, మొత్తం ₹{amt}. కొనసాగించమంటారా?",
        "ಸರಿ! {op}, {type}, {dep} ಕ್ಕೆ ಹೊರಡುತ್ತದೆ. ಸೀಟು {seats}, ಒಟ್ಟು ₹{amt}. ಮುಂದುವರಿಸಬೇಕೇ?",
        "Right! {op}, {type}, leaving at {dep}. {seats} seats, ₹{amt} in total. Shall I continue?"),
    "readback_what": (
        "{frm} నుంచి {to}, {date}, {op} {type}, {dep} బయలుదేరుతుంది, సీట్లు {seats}",
        "{frm} ಇಂದ {to}, {date}, {op} {type}, {dep} ಹೊರಡುವಿಕೆ, {seats} ಸೀಟು",
        "{frm} to {to}, {date}, {op} {type}, departs {dep}, {seats} seats"),
    "ask_seats": (
        "ఎన్ని సీట్లు కావాలి అండి?",
        "ಎಷ್ಟು ಸೀಟು ಬೇಕು?",
        "How many seats would you like?"),
    "no_route": (
        "ఆ రూట్‌లో బస్ లేదు అండి. ఈ రూట్‌లు ఉన్నాయి: {opts}.",
        "ಆ ಮಾರ್ಗದಲ್ಲಿ ಬಸ್ ಇಲ್ಲ. ಈ ಮಾರ್ಗಗಳು ಇವೆ: {opts}.",
        "I don't have buses on that route. These routes are available: {opts}."),
    "same_city": (
        "బయలుదేరే ఊరు, వెళ్ళే ఊరు ఒకటే అయ్యింది అండి. వెళ్ళాల్సిన ఊరు చెప్పండి.",
        "ಹೊರಡುವ ಊರು ಮತ್ತು ಹೋಗುವ ಊರು ಒಂದೇ ಆಗಿದೆ. ಹೋಗಬೇಕಾದ ಊರು ಹೇಳಿ.",
        "That's the same city for both. Please tell me where you're going."),
    "today": ("ఈ రోజు", "ಇಂದು", "today"),
    "tomorrow": ("రేపు", "ನಾಳೆ", "tomorrow"),
    "day_after": ("ఎల్లుండి", "ನಾಡಿದ್ದು", "the day after"),
    "pref_ac": ("ఏసీ కావాలి", "ಎಸಿ ಬೇಕು", "AC please"),
    "pref_nonac": ("నాన్ ఏసీ చాలు", "ನಾನ್ ಎಸಿ ಸಾಕು", "Non-AC is fine"),
    "pref_sleeper": ("స్లీపర్ కావాలి", "ಸ್ಲೀಪರ್ ಬೇಕು", "Sleeper please"),
    "pref_seater": ("సీటర్ చాలు", "ಸೀಟರ್ ಸಾಕು", "A seat is fine"),
    "pref_any": ("ఏదైనా పర్వాలేదు", "ಯಾವುದಾದರೂ ಪರವಾಗಿಲ್ಲ", "Anything is fine"),
}

GROUPS = {"common": COMMON, "mobile": MOBILE, "movie": MOVIE, "bus": BUS}


def t(group: str, key: str, lang: str, **kw) -> str:
    return GROUPS[group][key][idx(lang)].format(**kw)


def out_of_scope_name(key: str, lang: str) -> str:
    return OUT_OF_SCOPE_NAMES.get(key, ("ఆ సేవ", "ಆ ಸೇವೆ", "that"))[idx(lang)]


def local(d: dict, lang: str, fallback_key: str = "en") -> str:
    """Pick the right field from a per-language data object like {"en": .., "te": .., "kn": ..}."""
    key = {"te-en": "te", "kn-en": "kn", "en": "en"}.get(lang, "en")
    return d.get(key) or d.get(fallback_key) or ""
