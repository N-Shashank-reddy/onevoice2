"""All user-facing wording, in three languages: Telugu (te-en), Kannada (kn-en) and English (en).

Telugu and Kannada are written in their own scripts (not romanised) so the TTS engine pronounces them with a
regional accent. Numbers are written as digits here; `numbers.speechify` turns them into spoken words for TTS.

Tuple order in every entry: (Telugu, Kannada, English).
NOTE FOR REVIEWERS: this copy was written by an AI model. Have a native Telugu speaker and a native Kannada speaker
read it aloud before a public demo - wording, politeness level and local idiom are the things most likely to need tweaks.
"""
_IDX = {"te-en": 0, "kn-en": 1, "en": 2}

TX = {
    "greet": (
        "నమస్తే! నేను వన్ వాయిస్. 'నాకు సన్ డైరెక్ట్ రీఛార్జ్ చేయాలి' అని చెప్పండి.",
        "ನಮಸ್ಕಾರ! ನಾನು ಒನ್ ವಾಯ್ಸ್. 'ನನಗೆ ಸನ್ ಡೈರೆಕ್ಟ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು' ಎಂದು ಹೇಳಿ.",
        "Hi, I'm OneVoice. Say 'I want a Sun Direct recharge' to begin."),
    "ask_provider": (
        "ఏ ప్రొవైడర్ రీఛార్జ్ చేయాలి? ఈ డెమోలో సన్ డైరెక్ట్ మాత్రమే ఉంది.",
        "ಯಾವ ಪ್ರೊವೈಡರ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು? ಈ ಡೆಮೊದಲ್ಲಿ ಸನ್ ಡೈರೆಕ್ಟ್ ಮಾತ್ರ ಇದೆ.",
        "Which provider? This demo supports Sun Direct only."),
    "unsupported": (
        "{p} ఈ డెమోలో సపోర్ట్ చేయడం లేదు. దయచేసి సన్ డైరెక్ట్ ప్రయత్నించండి.",
        "{p} ಈ ಡೆಮೊದಲ್ಲಿ ಬೆಂಬಲಿತವಾಗಿಲ್ಲ. ದಯವಿಟ್ಟು ಸನ್ ಡೈರೆಕ್ಟ್ ಪ್ರಯತ್ನಿಸಿ.",
        "{p} is not supported in this demo. Please try Sun Direct."),
    "ask_sub": (
        "సరే అండి! మీ సబ్‌స్క్రైబర్ ఐడి చెప్పండి, లేదా డెమో అకౌంట్ వాడమంటారా?",
        "ಸರಿ! ನಿಮ್ಮ ಸಬ್‌ಸ್ಕ್ರೈಬರ್ ಐಡಿ ಹೇಳಿ, ಅಥವಾ ಡೆಮೊ ಖಾತೆ ಬಳಸಬೇಕೇ?",
        "Sure! Tell me your subscriber ID, or shall I use the demo account?"),
    "sub_missing": (
        "'{ref}' ఐడి డెమో డేటాలో దొరకలేదు. మళ్ళీ చెప్పండి, లేదా 'డెమో అకౌంట్' అనండి.",
        "'{ref}' ಐಡಿ ಡೆಮೊ ಡೇಟಾದಲ್ಲಿ ಸಿಗಲಿಲ್ಲ. ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಅಥವಾ 'ಡೆಮೊ ಖಾತೆ' ಎನ್ನಿ.",
        "I couldn't find '{ref}' in the demo data. Say it again, or say 'demo account'."),
    "plans_intro": (
        "సరే అండి! {ref} ఖాతాకి ప్లాన్లు చూపిస్తున్నాను. ఇవి శాంపిల్ డెమో ప్లాన్లు మాత్రమే, నిజమైన సన్ డైరెక్ట్ ఆఫర్లు కావు.",
        "ಸರಿ! {ref} ಖಾತೆಗೆ ಪ್ಲಾನ್‌ಗಳನ್ನು ತೋರಿಸುತ್ತಿದ್ದೇನೆ. ಇವು ಮಾದರಿ ಡೆಮೊ ಪ್ಲಾನ್‌ಗಳು ಮಾತ್ರ, ನಿಜವಾದ ಸನ್ ಡೈರೆಕ್ಟ್ ಆಫರ್‌ಗಳಲ್ಲ.",
        "Okay, showing plans for {ref}. These are sample demo plans, not live Sun Direct offers."),
    "no_plan": (
        "₹{amt} ప్లాన్ లేదు అండి. ఇవి ఉన్నాయి: {read}. మీకు ఏది కావాలి?",
        "₹{amt} ಪ್ಲಾನ್ ಇಲ್ಲ. ಇವು ಇವೆ: {read}. ನಿಮಗೆ ಯಾವುದು ಬೇಕು?",
        "There's no ₹{amt} plan. Available: {read}. Which one?"),
    "ask_plan": (
        "ఏ ప్లాన్ కావాలో చెప్పండి అండి.",
        "ಯಾವ ಪ್ಲಾನ್ ಬೇಕು ಹೇಳಿ.",
        "Which plan would you like?"),
    "ask_months": (
        "హెచ్ డి ప్యాక్ అయితే ఒక నెల కావాలా, లేక 3 నెలలు కావాలా?",
        "ಹೆಚ್ ಡಿ ಪ್ಯಾಕ್ ಆದರೆ ಒಂದು ತಿಂಗಳು ಬೇಕೇ, ಅಥವಾ 3 ತಿಂಗಳು ಬೇಕೇ?",
        "For an HD pack, would you like 1 month or 3 months?"),
    "ask_quality": (
        "ఆ కాలానికి సాధారణ ప్యాక్ ₹{a}, హెచ్ డి ప్యాక్ ₹{b}. మీకు ఏది కావాలి?",
        "ಆ ಅವಧಿಗೆ ಸಾಮಾನ್ಯ ಪ್ಯಾಕ್ ₹{a}, ಹೆಚ್ ಡಿ ಪ್ಯಾಕ್ ₹{b}. ನಿಮಗೆ ಯಾವುದು ಬೇಕು?",
        "For that period the regular pack is ₹{a} and the HD pack is ₹{b}. Which one?"),
    "ask_continue": (
        "అర్థం కాలేదు అండి. ₹{amt} ప్లాన్‌తో కొనసాగించమంటారా? 'అవును' లేదా 'వద్దు' అని చెప్పండి.",
        "ಅರ್ಥವಾಗಲಿಲ್ಲ. ₹{amt} ಪ್ಲಾನ್‌ನೊಂದಿಗೆ ಮುಂದುವರಿಸಬೇಕೇ? 'ಹೌದು' ಅಥವಾ 'ಬೇಡ' ಎಂದು ಹೇಳಿ.",
        "I didn't catch that clearly. Continue with the ₹{amt} plan? Say 'yes' or 'no'."),
    "readback": (
        "ధృవీకరించండి: {service}, ఖాతా {ref}, {plan}, ₹{amt}, {days} రోజులు. {mode} 'అవును' అని చెప్పండి, లేదా కన్ఫర్మ్ బటన్ నొక్కండి.",
        "ದೃಢೀಕರಿಸಿ: {service}, ಖಾತೆ {ref}, {plan}, ₹{amt}, {days} ದಿನಗಳು. {mode} 'ಹೌದು' ಎಂದು ಹೇಳಿ, ಅಥವಾ ಕನ್ಫರ್ಮ್ ಬಟನ್ ಒತ್ತಿ.",
        "Please confirm: {service}, account {ref}, {plan}, ₹{amt}, {days} days. {mode} Say 'yes' or tap Confirm."),
    "mode_demo": (
        "ఇది డెమో పేమెంట్ మాత్రమే - అసలు డబ్బులు ట్రాన్స్‌ఫర్ అవ్వవు.",
        "ಇದು ಡೆಮೊ ಪಾವತಿ ಮಾತ್ರ - ನಿಜವಾದ ಹಣ ವರ್ಗಾವಣೆಯಾಗುವುದಿಲ್ಲ.",
        "This is a demo payment - no money will be transferred."),
    "mode_upi": (
        "{payee} కి పేమెంట్ మీ యూపీఐ యాప్‌లో మీరే ఆథరైజ్ చేయాలి.",
        "{payee} ಗೆ ಪಾವತಿಯನ್ನು ನಿಮ್ಮ ಯುಪಿಐ ಆ್ಯಪ್‌ನಲ್ಲಿ ನೀವೇ ಅಧಿಕೃತಗೊಳಿಸಬೇಕು.",
        "You will authorise the payment to {payee} inside your UPI app."),
    "ambiguous": (
        "అర్థం కాలేదు అండి. ₹{amt} {service} కోసం 'అవును' లేదా 'వద్దు' అని చెప్పండి.",
        "ಅರ್ಥವಾಗಲಿಲ್ಲ. ₹{amt} {service} ಗಾಗಿ 'ಹೌದು' ಅಥವಾ 'ಬೇಡ' ಎಂದು ಹೇಳಿ.",
        "I'm not sure I understood. For ₹{amt} {service}, please say 'yes' or 'no'."),
    "confirmed_demo": (
        "ధృవీకరించబడింది. పైన ఉన్న 'డెమో పేమెంట్' బటన్ నొక్కండి - అసలు డబ్బులు పోవు.",
        "ದೃಢೀಕರಿಸಲಾಗಿದೆ. ಮೇಲಿರುವ 'ಡೆಮೊ ಪೇಮೆಂಟ್' ಬಟನ್ ಒತ್ತಿ - ನಿಜವಾದ ಹಣ ಹೋಗುವುದಿಲ್ಲ.",
        "Confirmed. Tap 'Run demo payment' at the top - no real money moves."),
    "confirmed_upi": (
        "ధృవీకరించబడింది. పైన ఉన్న 'పే విత్ యూపీఐ' బటన్ నొక్కండి. పేమెంట్ యూపీఐ యాప్‌లో మీరే ఆథరైజ్ చేయాలి.",
        "ದೃಢೀಕರಿಸಲಾಗಿದೆ. ಮೇಲಿರುವ 'ಪೇ ವಿತ್ ಯುಪಿಐ' ಬಟನ್ ಒತ್ತಿ. ಪಾವತಿಯನ್ನು ಯುಪಿಐ ಆ್ಯಪ್‌ನಲ್ಲಿ ನೀವೇ ಅಧಿಕೃತಗೊಳಿಸಬೇಕು.",
        "Confirmed. Tap 'Pay with UPI app' at the top. You authorise the payment inside the UPI app."),
    "tap_button": (
        "పేమెంట్ కోసం స్క్రీన్ పైన ఉన్న బటన్ నొక్కండి. నేను బటన్ నొక్కకుండా పేమెంట్ చేయను.",
        "ಪಾವತಿಗಾಗಿ ಪರದೆಯ ಮೇಲಿರುವ ಬಟನ್ ಒತ್ತಿ. ನಾನು ಬಟನ್ ಒತ್ತದೆ ಪಾವತಿ ಮಾಡುವುದಿಲ್ಲ.",
        "Please tap the button at the top of the screen. I won't start a payment by voice alone."),
    "denied": (
        "సరే, కొనసాగించలేదు. వేరే ప్లాన్ కావాలా?",
        "ಸರಿ, ಮುಂದುವರಿಸಲಿಲ್ಲ. ಬೇರೆ ಪ್ಲಾನ್ ಬೇಕೇ?",
        "Okay, not continuing. Want a different plan?"),
    "cancelled": (
        "సరే, రద్దు చేశాను. పేమెంట్ జరగలేదు. మళ్ళీ మొదలుపెట్టాలంటే 'రీఛార్జ్' అని చెప్పండి.",
        "ಸರಿ, ರದ್ದು ಮಾಡಿದ್ದೇನೆ. ಪಾವತಿ ಆಗಿಲ್ಲ. ಮತ್ತೆ ಶುರು ಮಾಡಲು 'ರೀಚಾರ್ಜ್' ಎಂದು ಹೇಳಿ.",
        "Okay, cancelled. No payment was made. Say 'recharge' to start again."),
    "restarted": (
        "సరే, కొత్తగా మొదలుపెట్టాం. 'రీఛార్జ్' అని చెప్పండి.",
        "ಸರಿ, ಹೊಸದಾಗಿ ಶುರು ಮಾಡೋಣ. 'ರೀಚಾರ್ಜ್' ಎಂದು ಹೇಳಿ.",
        "Okay, starting fresh. Say 'recharge' to begin."),
    "done": (
        "ఇది ఇప్పటికే పూర్తయింది లేదా పెండింగ్‌లో ఉంది. కొత్త రీఛార్జ్ కోసం 'రీఛార్జ్' అని చెప్పండి.",
        "ಇದು ಈಗಾಗಲೇ ಮುಗಿದಿದೆ ಅಥವಾ ಬಾಕಿ ಇದೆ. ಹೊಸ ರೀಚಾರ್ಜ್‌ಗಾಗಿ 'ರೀಚಾರ್ಜ್' ಎಂದು ಹೇಳಿ.",
        "That flow has already finished. Say 'recharge' to start a new one."),
    "unclear": (
        "క్షమించండి, అర్థం కాలేదు. కొంచెం మళ్ళీ చెప్పగలరా?",
        "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ. ಸ್ವಲ್ಪ ಮತ್ತೊಮ್ಮೆ ಹೇಳುತ್ತೀರಾ?",
        "Sorry, I didn't understand. Could you say that again?"),
    "empty": (
        "ఏమీ వినిపించలేదు. మళ్ళీ చెప్పండి లేదా టైప్ చేయండి.",
        "ಏನೂ ಕೇಳಿಸಲಿಲ್ಲ. ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ ಅಥವಾ ಟೈಪ್ ಮಾಡಿ.",
        "I didn't hear anything. Please try again or type instead."),
    "future": (
        "{svc} భవిష్యత్తులో వచ్చే సదుపాయం - ఈ ప్రోటోటైప్‌లో సన్ డైరెక్ట్ డీటీహెచ్ రీఛార్జ్ మాత్రమే ఉంది.",
        "{svc} ಮುಂದಿನ ದಿನಗಳಲ್ಲಿ ಬರುವ ಸೌಲಭ್ಯ - ಈ ಪ್ರೋಟೋಟೈಪ್‌ನಲ್ಲಿ ಸನ್ ಡೈರೆಕ್ಟ್ ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜ್ ಮಾತ್ರ ಇದೆ.",
        "{svc} is a future extension - this prototype only does Sun Direct DTH recharge."),
}

SERVICE = ("సన్ డైరెక్ట్ డీటీహెచ్ రీఛార్జ్", "ಸನ್ ಡೈರೆಕ್ಟ್ ಡಿಟಿಎಚ್ ರೀಚಾರ್ಜ್", "Sun Direct DTH recharge")
FUTURE_NAMES = {
    "electricity": ("కరెంట్ బిల్", "ವಿದ್ಯುತ್ ಬಿಲ್", "Electricity"),
    "shopping": ("షాపింగ్", "ಶಾಪಿಂಗ್", "Shopping"),
}

# --- shopkeeper-style plan pitch -------------------------------------------------------------------------------
PITCH = {
    "value": (
        "మీరు ఈ {pack} తీసుకోండి. ఇందులో {chs} లాంటి ఛానల్స్ వస్తాయి, ధర కేవలం ₹{amt}.{save}",
        "ನೀವು ಈ {pack} ತೆಗೆದುಕೊಳ್ಳಿ. ಇದರಲ್ಲಿ {chs} ಮುಂತಾದ ಚಾನೆಲ್‌ಗಳು ಬರುತ್ತವೆ, ಬೆಲೆ ಕೇವಲ ₹{amt}.{save}",
        "Take this {pack}. It has channels like {chs}, for just ₹{amt}.{save}"),
    "hd": (
        "లేదా హెచ్ డి లో చూడాలనుకుంటే ఈ {pack} తీసుకోండి. ఇందులో {chs} ఉంటాయి, దీని ధర ₹{amt}.",
        "ಅಥವಾ ಹೆಚ್ ಡಿ ಯಲ್ಲಿ ನೋಡಬೇಕೆಂದರೆ ಈ {pack} ತೆಗೆದುಕೊಳ್ಳಿ. ಇದರಲ್ಲಿ {chs} ಇರುತ್ತವೆ, ಇದರ ಬೆಲೆ ₹{amt}.",
        "Or if you want HD, take this {pack}. It includes {chs}, priced at ₹{amt}."),
    "save": (
        " విడివిడిగా నెల నెలా తీసుకుంటే ₹{full} అవుతుంది, అంటే ₹{s} ఆదా అవుతుంది.",
        " ತಿಂಗಳು ತಿಂಗಳು ತೆಗೆದುಕೊಂಡರೆ ₹{full} ಆಗುತ್ತದೆ, ಅಂದರೆ ₹{s} ಉಳಿತಾಯ.",
        " Buying month by month would cost ₹{full}, so you save ₹{s}."),
    "monthly": (
        "నెల నెలా రీఛార్జ్ చేసుకోవాలంటే ₹{a} లేదా ₹{b} ప్లాన్లు కూడా ఉన్నాయి.",
        "ತಿಂಗಳಿಗೊಮ್ಮೆ ರೀಚಾರ್ಜ್ ಮಾಡಲು ₹{a} ಅಥವಾ ₹{b} ಪ್ಲಾನ್‌ಗಳೂ ಇವೆ.",
        "If you prefer to recharge monthly, there are also the ₹{a} and ₹{b} plans."),
    "ask_which": ("మీకు ఏది కావాలి?", "ನಿಮಗೆ ಯಾವುದು ಬೇಕು?", "Which one would you like?"),
    "recommend": (
        "ఈ {pack} తీసుకోండి అండి. ధర ₹{amt}, రోజుకి ₹{cpd} మాత్రమే అవుతుంది.",
        "ಈ {pack} ತೆಗೆದುಕೊಳ್ಳಿ. ಬೆಲೆ ₹{amt}, ದಿನಕ್ಕೆ ₹{cpd} ಮಾತ್ರ ಆಗುತ್ತದೆ.",
        "Take this {pack}. It costs ₹{amt}, which works out to just ₹{cpd} a day."),
    "cheaper_per_day": (
        " ₹{other} ప్లాన్‌తో పోలిస్తే రోజుకి ₹{diff} తక్కువ.",
        " ₹{other} ಪ್ಲಾನ್‌ಗೆ ಹೋಲಿಸಿದರೆ ದಿನಕ್ಕೆ ₹{diff} ಕಡಿಮೆ.",
        " That's ₹{diff} less per day than the ₹{other} plan."),
    "hd_note": (
        " హెచ్ డి ఛానల్స్ కావాలంటే ₹{hd} ప్యాక్ తీసుకోవాలి, అది ₹{diff} ఎక్కువ.",
        " ಹೆಚ್ ಡಿ ಚಾನೆಲ್ ಬೇಕೆಂದರೆ ₹{hd} ಪ್ಯಾಕ್ ತೆಗೆದುಕೊಳ್ಳಬೇಕು, ಅದು ₹{diff} ಹೆಚ್ಚು.",
        " If you want HD channels, the ₹{hd} pack costs ₹{diff} more."),
    "selected": (
        "మంచి ఎంపిక అండి! {pack} - ఇందులో {chs} లాంటి ఛానల్స్ వస్తాయి. {days} రోజులు చెల్లుతుంది, ధర ₹{amt}.{save} కొనసాగించమంటారా?",
        "ಒಳ್ಳೆಯ ಆಯ್ಕೆ! {pack} - ಇದರಲ್ಲಿ {chs} ಮುಂತಾದ ಚಾನೆಲ್‌ಗಳು ಬರುತ್ತವೆ. {days} ದಿನಗಳ ಅವಧಿ, ಬೆಲೆ ₹{amt}.{save} ಮುಂದುವರಿಸಬೇಕೇ?",
        "Good choice! {pack} - channels like {chs}. Valid for {days} days, ₹{amt}.{save} Shall I continue?"),
}

PACK = {  # {m} months, {hd} the HD word (or empty)
    "one_month": ("ఒక నెల తెలుగు {hd}ప్యాక్", "ಒಂದು ತಿಂಗಳ ಕನ್ನಡ {hd}ಪ್ಯಾಕ್", "1-month {Region} {hd}pack"),
    "n_months": ("{m} నెలల తెలుగు {hd}ప్యాక్", "{m} ತಿಂಗಳ ಕನ್ನಡ {hd}ಪ್ಯಾಕ್", "{m}-month {Region} {hd}pack"),
}
HD_WORD = ("హెచ్ డి ", "ಹೆಚ್ ಡಿ ", "HD ")

PROMPT = {  # the first example chip on the home screen
    "te-en": "నాకు సన్ డైరెక్ట్ రీఛార్జ్ చేయాలి",
    "kn-en": "ನನಗೆ ಸನ್ ಡೈರೆಕ್ಟ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು",
    "en": "I want a Sun Direct recharge.",
}

_STATIC_SUGGEST = {
    "IDLE": ([PROMPT["te-en"]], [PROMPT["kn-en"]], [PROMPT["en"]]),
    "IDENTIFYING_INTENT": (["సన్ డైరెక్ట్"], ["ಸನ್ ಡೈರೆಕ್ಟ್"], ["Sun Direct"]),
    "COLLECTING_SUBSCRIBER": (["డెమో అకౌంట్ వాడండి"], ["ಡೆಮೊ ಖಾತೆ ಬಳಸಿ"], ["Use the demo account."]),
    "PLAN_SELECTED": (["అవును, కొనసాగించండి", "వద్దు"], ["ಹೌದು, ಮುಂದುವರಿಸಿ", "ಬೇಡ"], ["Yes, continue", "No"]),
}


def idx(lang: str) -> int:
    return _IDX.get(lang, 0)


def t(key: str, lang: str, **kw) -> str:
    return TX[key][idx(lang)].format(**kw)


def suggestions(state: str, lang: str, plans: list) -> list:
    """Tappable reply chips. Plan amounts come from the plan list so chips can never offer a plan that doesn't exist."""
    i = idx(lang)
    if state in _STATIC_SUGGEST:
        return list(_STATIC_SUGGEST[state][i])
    if state == "SHOWING_PLANS" and plans:
        best = max(plans, key=lambda p: (p["months"], not p["hd"]))
        hd = max((p for p in plans if p["hd"]), key=lambda p: p["months"], default=None)
        pick = [("{a} ప్లాన్", "{a} ಪ್ಲಾನ್", "The {a} plan"), ("{a} హెచ్ డి ప్యాక్", "{a} ಹೆಚ್ ಡಿ ಪ್ಯಾಕ್", "The {a} HD pack")]
        out = [pick[0][i].format(a=best["amount"])]
        if hd:
            out.append(pick[1][i].format(a=hd["amount"]))
        return out
    if state == "AWAITING_CONFIRMATION" and plans:
        cheap = min(plans, key=lambda p: p["amount"])
        return [("అవును", "ಹೌದು", "Yes")[i], ("{a} ప్లాన్ కావాలి", "{a} ಪ್ಲಾನ್ ಬೇಕು", "Make it the {a} plan")[i].format(a=cheap["amount"])]
    return []
