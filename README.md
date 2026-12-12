# OneVoice

**Speak naturally. Get things done.** A voice-first Telugu / Kannada / English assistant for four everyday Indian
services - **mobile recharge, DTH recharge, movie tickets and bus tickets** (Scaler x Wispr Flow - India Runs on Voice).

You pick your language on the first screen, say what you need, and OneVoice asks one short question at a time, explains
the options like a friendly shopkeeper, **says which one it would take and why - with the numbers** - reads the order
back, and only then hands off to a payment button.

> **This is a prototype.** Every price, pack, showtime, fare, timing and seat count is **sample data**. Operator, cinema,
> film and bus-company names are real so the demo reads as Indian, but the figures attached to them are illustrative and
> are labelled as sample throughout. The default payment is a **simulated demo** - no money moves, nothing is recharged
> and no ticket or seat is ever booked.

## Run it (no API keys needed)

```bash
docker compose up --build
```

| What | URL |
|---|---|
| App (open this) | http://localhost:5173 |
| API health | http://localhost:8000/health |
| API docs | http://localhost:8000/docs |

Without Docker:

```bash
# terminal 1
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000
# terminal 2
cd frontend && npm install && npm run dev        # http://localhost:5173 (proxies /api to :8000)
```

## Try the demo flow (works with no keys, via text or the suggestion chips)

**First screen: pick a language** - తెలుగు or ಕನ್ನಡ as the big choices, English as the small one. The choice is
remembered and can be changed from the header. Replies are written in the language's own script, and the voice is given
native-script text with prices spoken as words, so it sounds regional rather than like English read in a Telugu accent.

Then pick one of the four cards, or just say what you want.

### Mobile recharge
`నాకు మొబైల్ రీఛార్జ్ చేయాలి` -> number (or `డెమో నంబర్`) -> network -> *how do you use the phone?* (data / calls / OTT)
-> *for how long?* -> packs with a **"Best for you"** card: "take the ₹349 pack: 2 GB a day for 28 days with unlimited
calls - just ₹12 a day". Ask `ఏది మంచిది?` at any time.

### Movie tickets
`ಸಿನಿಮಾ ಟಿಕೆಟ್ ಬೇಕು` -> city -> film -> morning/afternoon/evening/night -> a recommended showtime with the reason
("₹250, 94 seats free; the IMAX show is ₹240 more"). **Demo only - no seat is held.**

### Bus tickets
`బస్ టికెట్ కావాలి` -> `హైదరాబాద్ నుంచి బెంగళూరు` -> today/tomorrow -> AC or not, sleeper or seat -> the best-value bus
with the reason (fare vs the fastest, rating, comfort match). **Demo only - no seat is booked.**

### DTH recharge
Telugu: `నాకు సన్ డైరెక్ట్ రీఛార్జ్ చేయాలి` (or the romanised `Naaku Sun Direct recharge cheyyali.`)

1. Say/type the request -> asks for a subscriber ID or the demo account
2. `డెమో అకౌంట్ వాడండి` / `Demo account use cheyyi.` -> **explains the plans like a shopkeeper**: "take this 3-month Telugu
   pack, it has these channels, price ...; or if you want HD, take this one ...", then offers the monthly plans
3. Choose by **price** (`699`, `రెండు వందల యాభై`), by **duration / quality** (`3 నెలల`, `HD`, `3 nelalu`), or tap a card
   (if you give only one of duration/quality it asks the other: "regular or HD?")
4. `అవును` -> reads back service, account, plan and amount -> say `అవును` or tap **Confirm**
5. The **review / payment buttons pop up pinned at the top of the screen**; tap **Run demo payment** ->
   "Demo payment successful - no money was transferred"

Kannada: `ನನಗೆ ಸನ್ ಡೈರೆಕ್ಟ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು` -> `ಡೆಮೊ ಖಾತೆ ಬಳಸಿ` -> same flow with Kannada packs (Udaya, Colors Kannada ...).

Also try: `no`, `cancel`, `go back`, `Tata Play recharge`, an ambiguous reply like `hmm`, a price that does not exist
(`350`), and something out of scope like `కరెంట్ బిల్ కట్టాలి` or `రైలు టికెట్` - OneVoice corrects you gently in your
language and shows the four cards again. Saying just `recharge` or `ticket` makes it ask which one you mean.

> Plans, prices, **channel lists, showtimes and bus timings are sample data**. Real operator, cinema, film and bus-company
> names are used only so the demo reads as Indian; the numbers beside them are not live offers or live availability.

## Configuration (`.env`, all optional - see `.env.example`)

- **Speech**: set `SARVAM_API_KEY` to enable microphone transcription and spoken replies (`te-IN`, `kn-IN`, `en-IN`).
  To change the voice set `SARVAM_TTS_SPEAKER` (check Sarvam's docs for the speakers your model supports). Without it the UI says
  "Speech service not configured", text input stays available, and replies use the browser's built-in voice
  (labelled as a fallback in code; quality for Telugu depends on your device).
- **LLM**: `LLM_PROVIDER=anthropic|openai` + `LLM_API_KEY`. The LLM only classifies intent; amounts and account IDs
  always come from regex on your own words, and the backend state machine controls every action.
- **Live data (optional)**: `LIVE_DTH_PLANS_URL`, `LIVE_MOBILE_PLANS_URL`, `LIVE_MOVIE_SHOWS_URL`, `LIVE_BUS_SEARCH_URL`.
  Leave them blank (the default) and everything runs on the bundled sample data, labelled as sample. Point one at an
  official/public API you are **permitted** to use - or your own proxy in front of one - and that service shows live data
  with its "as of" time instead. Nothing is scraped, every call is time-limited (`LIVE_SOURCE_TIMEOUT`, default 3 s) and
  politely cached, and any failure falls back to sample data and says so on screen. No live source is built in: at the time
  of writing, no free public API was found for Indian mobile tariffs, DTH packs, cinema showtimes or bus availability, and
  the sites that have the data forbid scraping (see the audit log in `OneVoice_Round2_Build_Spec.md`).
- **Payments**: `PAYMENT_MODE=demo` (default). `upi_intent` enables a UPI deep-link only when a valid
  `UPI_MERCHANT_VPA`, `UPI_MERCHANT_NAME` and `UPI_MERCHANT_VERIFIED=true` are all set - otherwise it falls back to demo.
  Even then, opening a UPI app is **never** reported as success: the app shows "UPI app opened - payment not verified yet"
  and "Payment status not verified", because no gateway/server-side verification is integrated.

## Live demo on Render (optional)

`render.yaml` + `Dockerfile.render` deploy the whole app as one web service. On render.com: **New -> Blueprint** ->
pick this repo -> **Apply**. Do **not** add `SARVAM_API_KEY` or an LLM key to a public deployment (no rate limiting);
without keys it runs in demo mode with the browser's voice. The free tier sleeps when idle (first load can be slow).

## Tests

```bash
# backend (no keys needed)
cd backend && pip install -r requirements.txt && python -m pytest -q

# frontend UI tests: start the backend first (uvicorn app.main:app --port 8000), then
cd frontend && npm install && VITE_API_BASE=http://localhost:8000 npm test
```

## Layout

`backend/app/{api,agent,speech,services,payments,data,models}` - see `OneVoice_Round2_Build_Spec.md` (audit log at the bottom)
for the requirement-by-requirement status, deviations and known gaps.

## Safety

OneVoice never asks for or stores a UPI PIN, OTP, password or card detail. The frontend never supplies an amount; the
backend looks it up from the selected plan. The LLM cannot trigger payment or recharge.
