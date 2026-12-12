# OneVoice — Round 2 Build Specification

**Hackathon:** Scaler × Wispr Flow — India Runs on Voice  
**Theme:** Everyday Access for All  
**Prototype focus:** Telugu-English voice-first DTH recharge  
**Product promise:** Speak naturally in your preferred language. OneVoice guides you through a digital service without making you navigate multiple screens.

---

## 1. What to build

Build a mobile-first web application called **OneVoice**. Its primary task must be completed mainly through voice:

1. User speaks a DTH recharge request.
2. OneVoice transcribes the speech and shows the recognized text.
3. The backend identifies the intent, provider, amount and missing details.
4. OneVoice asks conversational follow-up questions.
5. The backend retrieves matching plans from local mock data.
6. User selects a plan by voice or text.
7. OneVoice reads back the provider, subscriber/account reference, plan and amount.
8. User explicitly confirms.
9. OneVoice hands off to a UPI payment app (PhonePe, Google Pay or another supported UPI app) when a valid payment configuration exists.
10. The app handles the return from the payment app and reports only what can be verified.
11. For the hackathon's offline/demo mode, provide a clearly labelled simulated payment path. Never represent a simulated payment as a real payment or recharge.

This is a **working prototype**, not a production recharge platform. The DTH plans, subscriber lookup and recharge execution may use mock data. Voice capture, transcription integration, conversation handling, plan selection, confirmation and the app's own transaction state should be real working code.

## 2. Scope: keep it focused

### Required core flow

- Sun Direct DTH recharge (mock service data)
- Telugu-English code-mixed voice input
- Text input fallback
- Speech-to-text (STT)
- Conversational clarification
- Plan retrieval and selection
- Text-to-speech (TTS) response
- Explicit confirmation
- UPI app handoff demonstration
- Simulated payment/recharge fallback
- Clear status and error handling

### Optional extensions

Do not build these before the DTH flow works end to end:

- Shopping/product comparison
- Electricity bill lookup/payment
- Other DTH providers
- Hindi, Tamil, Kannada and English UI/locales

Show optional services as future extensions only if time permits. Do not let them distract from the primary flow.

## 3. Recommended technology

| Layer | Suggested technology | Responsibility |
|---|---|---|
| Frontend | React + Vite | Mobile-first interface and voice controls |
| Backend | Python + FastAPI | Conversation orchestration and service APIs |
| Speech-to-text | Sarvam AI (or another Indian-language STT provider) | Convert speech to text |
| Text-to-speech | Sarvam AI (or another Indian-language TTS provider) | Speak assistant responses |
| LLM | GPT or Claude, behind a provider adapter | Interpret natural language and manage dialogue |
| Data | Local JSON initially; PostgreSQL only if needed | Mock subscribers, plans and demo transactions |
| Containerization | Docker + Docker Compose | Reproducible local startup |

Keep the application usable at startup without API keys. The home screen and demo workflow must load even if external AI credentials are absent.

### Provider adapters

Keep provider-specific code behind small interfaces, for example:

- `SpeechToTextProvider.transcribe(audio, language_hint)`
- `TextToSpeechProvider.synthesize(text, language)`
- `ConversationProvider.extract_intent(message, conversation_context)`

If a key is missing or a provider is unavailable:

- Show a clear message such as `Speech service not configured`.
- Keep text input available.
- Provide a deterministic demo conversation path so judges can test the DTH workflow without secrets.
- Never silently pretend that live STT/TTS/LLM processing occurred when it did not.

## 4. Suggested repository structure

```text
onevoice/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── VoiceButton.jsx
│   │   │   ├── TextComposer.jsx
│   │   │   ├── ConversationView.jsx
│   │   │   ├── PlanCard.jsx
│   │   │   ├── RechargeSummary.jsx
│   │   │   ├── PaymentOptions.jsx
│   │   │   └── StatusMessage.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── hooks/
│   │   │   └── useVoiceInput.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── Dockerfile
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── conversation.py
│   │   │   ├── plans.py
│   │   │   └── payments.py
│   │   ├── agent/
│   │   │   ├── intent.py
│   │   │   └── conversation.py
│   │   ├── speech/
│   │   │   ├── stt.py
│   │   │   └── tts.py
│   │   ├── services/
│   │   │   ├── router.py
│   │   │   └── dth_recharge.py
│   │   ├── payments/
│   │   │   ├── upi.py
│   │   │   └── demo_payment.py
│   │   ├── data/
│   │   │   ├── plans.json
│   │   │   └── subscribers.json
│   │   └── models/
│   │       └── schemas.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

You may simplify this structure. Keep modules separate enough that speech, intent handling, DTH plan lookup and payment handoff are not all mixed into one file.

## 5. User experience and screen requirements

### Home screen

- Product name: **OneVoice**
- Tagline: **Speak naturally. Get things done.**
- Large microphone button labelled **Speak to OneVoice**
- Text input as an alternative
- Language selector, with Telugu-English as the default demo mode
- Conversation transcript
- Clear listening, processing and speaking indicators
- Cancel/restart control
- Mobile-first responsive layout

Do not make users fill out a long form. Ask for one missing detail at a time in conversation.

### Conversation behavior

Example:

**User:** "Naaku Sun Direct recharge cheyyali."

**OneVoice:** "Sure! Mee subscriber ID cheppandi, leda demo account use cheyyala?"

**User:** "Demo account use cheyyi."

**OneVoice:** "Okay. Mee account kosam available plans chupisthanu."

Show plan cards and read the options aloud.

**OneVoice:** "₹250 plan with 30 days validity, or ₹299 plan with 30 days validity. Renditilo edi kavali?"

**User:** "299 rupees plan select cheyyi."

**OneVoice:** "Sun Direct demo account ki ₹299 plan select chesaru. Continue cheyyala?"

After the user selects continue, show the payment summary and ask for explicit confirmation before opening a payment app.

## 6. DTH mock data

Use clearly fictional demo subscriber data and sample plans. Do not use real customer information.

Example plan data:

```json
[
  {
    "id": "SD250",
    "provider": "Sun Direct",
    "name": "Demo Value Pack",
    "amount": 250,
    "validity_days": 30,
    "description": "Sample demo plan"
  },
  {
    "id": "SD299",
    "provider": "Sun Direct",
    "name": "Demo Family Pack",
    "amount": 299,
    "validity_days": 30,
    "description": "Sample demo plan"
  }
]
```

Label all plans as sample/demo data in the interface and pitch. Do not imply that these are current live Sun Direct offers.

## 7. UPI handoff: PhonePe / Google Pay

### Important distinction

The prototype should demonstrate a **UPI app handoff**, not pretend to be a payment gateway.

A UPI payment intent can ask the user's device to open an installed UPI app. The user must review the payment details and authorize payment inside that app using its own secure flow.

OneVoice must never collect or store:

- UPI PIN
- OTP
- Payment passwords
- Card PIN or banking credentials

Never ask the user to share these details in the chat or voice conversation.

### Before opening a UPI app

Show a clear confirmation summary:

- Service: Sun Direct DTH recharge
- Demo subscriber/account reference
- Selected plan
- Amount
- Payee/merchant name and verified UPI ID, if a legitimate payment integration has been configured
- A statement explaining whether this is a real payment or a demo

Require an explicit user action such as **Continue to UPI app**. A spoken confirmation can be accepted only if the app clearly reads back the exact amount and service first. Do not open a payment app based solely on an ambiguous request.

### UPI intent format

For a legitimate merchant integration, a UPI deep link commonly follows this shape:

```text
upi://pay?pa=MERCHANT_VPA&pn=MERCHANT_NAME&am=299.00&cu=INR&tn=SunDirectRecharge
```

Parameters:

- `pa`: verified merchant UPI ID (payee VPA)
- `pn`: merchant/payee name
- `am`: amount in INR
- `cu`: currency, usually INR
- `tn`: transaction note

Build the URI with a URL-encoding library. Do not concatenate untrusted user text directly into a URI.

**Do not invent a merchant VPA or use a personal UPI ID.** A real payment requires a valid, authorized merchant/payee setup and a real service-provider/recharge arrangement. A UPI deep link by itself does not perform the DTH recharge.

### Choosing PhonePe or Google Pay

On supported Android devices, a generic UPI intent may show compatible UPI apps for the user to choose from. If you implement app-specific schemes, verify the current scheme and platform behavior before relying on them. Do not promise that a particular app will open on every device.

For the prototype:

1. Provide a **Pay with UPI app** action only when valid merchant configuration is present.
2. On supported mobile devices, launch the UPI intent.
3. If no compatible app is available, show a helpful fallback message.
4. On desktop or unsupported browsers, explain that UPI app handoff is available on a compatible mobile device.
5. Include a separate **Run demo payment** option for judges and local testing.

### Payment result and return handling

Do not treat the fact that the UPI app opened as proof of payment.

Do not mark a payment as successful merely because:

- The user tapped the UPI button.
- The app was launched.
- The browser returned to OneVoice.
- The user says "I paid."

A production-grade integration needs a trusted payment provider/gateway or merchant-side verification of the transaction. A client-side UPI return/deep-link response is not, by itself, authoritative proof of settlement.

For this hackathon prototype:

- If using mock mode, label the result **Demo payment successful — no money was transferred**.
- If using a real authorized payment provider, show success only after server-side verification using that provider's documented mechanism.
- If the result cannot be verified, show **Payment status not verified** and let the user retry or check status.
- Do not automatically trigger a DTH recharge unless an authorized DTH service integration confirms that it is supported.

### Recommended prototype payment modes

Use an explicit configuration flag:

- `PAYMENT_MODE=demo` (default): no external payment app and no real money. Demonstrate the confirmation and simulated completion.
- `PAYMENT_MODE=upi_intent`: enabled only when a verified merchant VPA and an authorized payment/recharge setup are configured.

The app must start safely with `PAYMENT_MODE=demo` and no secrets.

## 8. Backend workflow and safety rules

Use a simple state machine rather than relying entirely on free-form LLM output.

Suggested states:

```text
IDLE
  -> IDENTIFYING_INTENT
  -> COLLECTING_SUBSCRIBER
  -> SHOWING_PLANS
  -> PLAN_SELECTED
  -> AWAITING_CONFIRMATION
  -> PAYMENT_HANDOFF or DEMO_PAYMENT
  -> PAYMENT_PENDING / PAYMENT_VERIFIED / PAYMENT_NOT_VERIFIED
  -> RECHARGE_PENDING / DEMO_COMPLETE
```

Rules:

1. Validate provider, plan ID, amount and subscriber reference on the backend.
2. Never trust an amount supplied by the frontend; look it up from the selected plan.
3. Require explicit confirmation before payment handoff.
4. Allow the user to cancel at any point before payment.
5. Do not store OTPs, UPI PINs or payment credentials.
6. Do not claim that a real recharge succeeded without authoritative service confirmation.
7. Keep demo and real-payment states visually distinct.
8. Ask the user to repeat only the unclear part if speech recognition is uncertain.
9. Preserve the recognized transcript so users can correct mistakes.
10. Do not let an LLM directly call payment or recharge execution. The backend must validate and control those actions.

## 9. Suggested API endpoints

Keep the API small:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/conversation/message` | Process text/transcribed message |
| POST | `/api/speech/transcribe` | Transcribe uploaded audio |
| POST | `/api/speech/synthesize` | Generate assistant audio |
| GET | `/api/dth/plans` | Retrieve mock plans |
| POST | `/api/dth/validate-selection` | Validate selected plan/account |
| POST | `/api/payments/prepare` | Prepare a payment summary/UPI intent |
| POST | `/api/payments/demo` | Run a clearly labelled demo payment |
| GET | `/api/payments/{transaction_id}` | Retrieve payment status |

The frontend should call the backend for plan and transaction logic. Do not hardcode the whole conversation as a sequence of frontend messages.

## 10. Docker and startup requirements

The repository must include:

- `docker-compose.yml`
- Frontend Dockerfile
- Backend Dockerfile
- `.env.example`
- `.gitignore`
- README with exact startup commands

The app must start without API keys. Example local setup:

```bash
docker compose up --build
```

Document the local frontend and backend URLs in the README. Add a health endpoint and make sure the frontend can reach the backend in the Docker network.

Do not commit `.env`, API keys, private credentials, real subscriber data or payment secrets.

## 11. Testing checklist

Before submitting, test these cases:

- App starts with no API keys.
- Home screen loads on desktop and mobile.
- Text-based demo flow works even if STT is not configured.
- Microphone permission denial is handled gracefully.
- Telugu-English speech transcript is displayed when STT is configured.
- User can correct a misheard amount.
- Missing subscriber details trigger a follow-up question.
- Only valid mock plans are shown.
- User can select a plan by voice or text.
- Incorrect or ambiguous confirmation does not proceed.
- User can cancel before payment.
- Demo payment is visibly labelled as simulated.
- UPI handoff is available only with valid configuration.
- Opening a UPI app is not reported as payment success.
- Payment status is not marked successful without trusted verification.
- No OTP or UPI PIN is requested or stored.
- Docker Compose starts the project from a fresh clone.

Ask a friend to clone the public GitHub repository and run the documented command on their machine.

## 12. Three-minute demo video outline

**0:00–0:20 — Problem**

Show how a user who is more comfortable speaking Telugu can struggle with text-heavy digital service flows.

**0:20–0:45 — Start conversation**

Say: "Naaku Sun Direct recharge cheyyali." Show the transcript and OneVoice's spoken follow-up.

**0:45–1:30 — Complete the flow**

Use the demo subscriber, retrieve sample plans, select the ₹299 plan and show the summary.

**1:30–2:00 — Payment confirmation**

Show the explicit confirmation screen. Demonstrate the demo payment path. If a legitimate UPI setup is available, demonstrate the UPI app handoff without exposing private payment information.

**2:00–2:30 — Language and recovery**

Demonstrate a Telugu-English follow-up, correction of a misunderstood amount, or text fallback.

**2:30–3:00 — Architecture and impact**

Briefly explain STT, conversation handling, DTH service routing, TTS and the opportunity to extend the same pattern to other everyday services.

## 13. Pitch deck points

Cover the four items requested by the hackathon:

1. **Problem and solution:** Regional-language users face friction when everyday services require typing and navigating text-heavy apps. OneVoice provides a voice-first conversational interface.
2. **Who it is for and potential reach:** Start with Telugu-speaking users who prefer voice interaction, including older adults and first-time digital-service users. Present any user estimates as assumptions unless supported by a cited source.
3. **Dependencies and resilience:** Explain the STT, TTS and LLM providers; disclose costs and API dependency risks; describe text fallback, mock mode and provider adapters.
4. **Launch plan:** Pilot with a small group of Telugu-speaking families and users in the local community; observe task completion, recognition errors and trust; improve before expanding to other languages and services.

## 14. Definition of done

The prototype is ready when a new user can open OneVoice, speak or type a DTH recharge request, receive a relevant follow-up, view sample plans, select one, review the exact amount, explicitly confirm and complete a clearly labelled demo transaction. If a legitimate payment integration is configured, the app may hand off to a UPI app, but it must never claim payment success without trusted verification.

**Build one reliable voice-first workflow. Do not spend the remaining time building a full super-app.**


---
---

# AUDIT LOG (appended by Claude — original spec above is unmodified)

This section is updated on every build or change. Newest entry first. Each entry lists what changed, which spec clauses it
touches, how it was verified, and what is **not** verified.

## Change log

### v0.3.0 — 2026-12-11 — Four services, language chooser first, advice engine, dynamic UI

**Request (user):** run `ENHANCEMENT_PROMPT.md` — upgrade OneVoice from a single-service prototype to a multi-service voice
assistant. Follow-up instruction during the build: *"I am submitting this prototype in India — add Indian movies and recharge
plans according to India."* The user also asked for **code only, no test-writing** this session.

**What changed**

1. **Language chooser first.** A full-screen first page offers తెలుగు and ಕನ್ನಡ as large tappable cards (native script) with
   English as a small secondary link. The choice is remembered in `localStorage`, the greeting is fetched from the backend in
   that language and spoken, and the language can be changed later from the header (which also restarts the session).
2. **Four services** behind one voice layer: **mobile recharge** (new), **DTH recharge** (existing), **movie tickets** (new),
   **bus tickets** (new). They are shown as friendly cards (icon + native name + accent colour) and are also reachable by
   speech ("mobile recharge cheyyali", "ಬಸ್ ಟಿಕೆಟ್ ಬೇಕು").
3. **Gentle correction.** Out-of-scope asks (electricity, train, flight, gas, water, food, shopping, banking) are named back
   politely in the user's language, followed by what OneVoice *can* do and the four cards again. A bare "recharge" or
   "ticket" asks which one rather than guessing. Nothing dead-ends.
4. **Advice, not just explanation.** Every service has a deterministic `recommend()` that quotes the numbers it used:
   - *mobile* — one question on how the phone is used (data / calls / OTT) and one on duration, then cost per day, data per
     day, OTT inclusion, a per-day comparison with the runner-up and the saving against repeated monthly packs;
   - *DTH* — extended with an explicit "I suggest …" line: cost per day, saving vs month-by-month, and what HD would add;
   - *movie* — city, film, time of day; suggests the show that fits the window, has room for the group and costs least,
     and says how much more the IMAX/4DX alternative would be;
   - *bus* — from, to, date, then AC/non-AC and sleeper/seater; a documented value rule (fare + ₹2 per extra minute on the
     road − ₹120 per rating point) picks the bus and the reply explains it against the cheapest and the fastest.
   "Which is better?" (`ఏది మంచిది?` / `ಯಾವುದು ಒಳ್ಳೆಯದು?`) can be asked at any point, and the user can still change their mind.
5. **Data sources.** New `services/sources.py` defines one contract — `{items, source: "live"|"sample", as_of, note}` — used by
   all four services, with a 300 s polite cache, a short timeout and fallback to sample data on *any* problem.
   **Live-source investigation (honest result): no permitted public API was found for any of the four.** Indian mobile tariffs
   (Jio/Airtel/Vi/BSNL) are published only on operator sites and apps whose terms do not permit scraping; recharge-aggregator
   APIs are commercial and need a signed merchant agreement. Same picture for DTH packs. Cinema showtimes: BookMyShow/District
   terms forbid automated collection and no open showtime API exists. Bus availability: RedBus/AbhiBus APIs are partner-only
   and the state RTCs (TGSRTC, APSRTC, KSRTC) publish no open-data endpoint. **Nothing was scraped.** So all four ship sample
   data, labelled as sample in the UI badge, on every option card and in the spoken reply. A deployment that signs up with a
   permitted provider can point `LIVE_DTH_PLANS_URL` / `LIVE_MOBILE_PLANS_URL` / `LIVE_MOVIE_SHOWS_URL` / `LIVE_BUS_SEARCH_URL`
   at it with no code change; "live" is then shown with its `as_of` time, and a failure falls back to sample and says so.
6. **Indian sample data** (per the user's follow-up): real operator names with current-shape Indian prepaid packs (₹299 1 GB/day,
   ₹349 2 GB/day, ₹859 84-day, ₹3599 annual, BSNL as the low-cost option); real recent Telugu and Kannada films (Pushpa 2,
   Kalki 2898 AD, HanuMan, Sankranthiki Vasthunam, Kantara: Chapter 1, KGF: Chapter 2, Max) in Hyderabad, Vijayawada,
   Bengaluru and Mysuru with real well-known cinemas; real intercity operators (TGSRTC, APSRTC, KSRTC, Orange, VRL, SRS,
   Sugama, IntrCity, Morning Star, Diwakar, Kaveri) on real routes. **The names are real; every price, showtime, timing,
   rating and seat count is an illustrative sample value and is labelled as such.**
7. **Dynamic UI.** Per-service accent colour drives the whole screen; a 5-step progress indicator (Service → Details → Choose →
   Confirm → Pay); detail chips that update live as the user gives them; option cards with a "Best for you" badge carrying the
   computed reason; a live transcript bubble while speaking (browser recognition) and a mic that breathes with the real
   microphone level plus a small waveform; `prefers-reduced-motion` disables every animation; the review/payment sheet still
   pins to the top and the chat still scrolls inside its own box; typing and chips work whenever speech does not.
8. **Numbers.** `numbers.py` extended from 999 to **99 999** in both languages (Telugu వెయ్యి/వేల, Kannada ಸಾವಿರ/ಸಾವಿರದ), plus
   decimals ("1.5 GB" → "ఒకటి పాయింట్ ఐదు"), 10-digit phone numbers read digit by digit, and clock times read as
   "<part of day> <hour> <minutes>". `parse_amount_words` now understands spoken thousands.

**Files added:** `backend/app/agent/{flows.py, slots.py, copy_services.py}`,
`backend/app/services/{sources.py, catalog.py, advisor.py, mobile_recharge.py, movie_booking.py, bus_booking.py}`,
`backend/app/data/{mobile_plans.json, movies.json, buses.json}`,
`frontend/src/components/{LanguageChooser, ServiceCards, StepProgress, DetailChips, OptionCard, OrderSummary}.jsx`.
**Files changed:** `agent/{conversation.py, intent.py, copy.py, numbers.py}`, `services/{dth_recharge.py, pitch.py, router.py}`,
`api/{plans.py, payments.py}`, `payments/{store.py, demo_payment.py}`, `config.py`, `main.py`,
`frontend/src/{App.jsx, styles.css, index.html, hooks/useVoiceInput.js, services/api.js,
components/{ConversationView, VoiceButton, PaymentOptions}.jsx}`, `CLAUDE.md`, `.env.example`.
**Files removed:** `frontend/src/components/{PlanCard, RechargeSummary}.jsx` (superseded by `OptionCard` / `OrderSummary`).

**API changes**
- `GET /api/services?language=` — new: the four service cards, the progress-step labels and the spoken greeting.
- `GET /api/mobile/plans`, `GET /api/movie/shows`, `GET /api/bus/search` — new, each returning option cards + `data_source`.
- `GET /api/dth/plans`, `POST /api/dth/validate-selection` — unchanged behaviour (router prefix refactored to `/api`).
- `POST /api/conversation/message` — same request; the response gains `service`, `services`, `steps`, `step`, `details`,
  `options`, `recommended_id`, `recommend_reason`, `data_source`, `selected_id`. Existing fields (`reply`, `speech`, `plans`,
  `summary`, `selected_plan_id`, `suggestions`, `notices`, …) are unchanged, so an older client still works for DTH.
- `POST /api/payments/prepare` — same request/response shape, now service-agnostic: the order is built by
  `agent.conversation.build_order()`. `payments.store.create()` now takes an order dict instead of (plan, subscriber).
- `GET /health` — adds `capabilities.services.<key>.data = "live"|"sample"`.

**Safety rules re-checked:** backend still decides every price and total (the client only ever sends text); no payment without
a button tap; demo payment still says "Demo payment successful - no money was transferred" and now also "no ticket or seat was
booked"; no PIN/OTP/password is ever requested; app starts with no `.env`; all new env vars are optional and documented;
nothing is scraped; movie and bus are explicitly demo-only in the reply, on the card and in the summary.

**Verified by running it (backend, this machine, no keys):**
- full Telugu mobile flow: service → number → operator → usage → duration → options + advice → "ఏది మంచిది?" → select →
  readback → confirm;
- full Kannada movie flow: city → film → time → recommendation with the IMAX price comparison → select → readback;
- full Telugu bus flow: from/to in one sentence → date → comfort → re-ranked recommendation after "ఏసీ స్లీపర్ కావాలి";
- DTH regression in Telugu: unchanged wording, now ending with an explicit "I suggest the 3-month pack, ₹8 a day, saves ₹51";
- out-of-scope correction for "కరెంట్ బిల్" and "రైలు టికెట్", and the four cards returned with it;
- `POST /api/payments/prepare` → `POST /api/payments/demo` for a **bus** booking through the HTTP API, including the honest
  status label and notice;
- `GET /health`, `GET /api/services` in both languages; all five data files parse.

**NOT verified (do not claim otherwise):**
- **No test suite was run or written this session** — the user explicitly asked for code only. `backend/tests/test_flow.py` and
  the frontend tests have not been executed against this build; `frontend/src/App.test.jsx` targets the old single-service UI
  and is expected to need rewriting.
- **The frontend was not built or opened.** Node/npm is not installed on this machine, so `npm run build`, `npm test` and any
  visual check of the new UI (language chooser, cards, badges, waveform) are unverified. Review and build before demoing.
- **Docker was not run** (`docker compose up --build`) and the Render image was not built here.
- Audio quality, TTS pronunciation of the new Telugu/Kannada wording, and mobile-phone layout cannot be checked from here.
- **All new Telugu and Kannada copy is AI-written and unreviewed by native speakers.** Known rough edges already spotted:
  "ಬೆಂಗಳೂರು ನಲ್ಲಿ" should probably be "ಬೆಂಗಳೂರಿನಲ್ಲಿ", and singular/plural agreement for "1 seat" is approximate.
- Live-source reliability is untested by definition: no live endpoint was configured, so only the sample path has run.
- Intent/slot accuracy on real code-mixed speech (as opposed to typed text and chips) is unmeasured.

**Assumptions / deviations**
- DTH keeps its own hand-written branch in `conversation.py` rather than being folded into the generic engine, so its
  behaviour and wording — the reference tone — could not regress.
- Mobile circle is inferred from the chosen language (Telugu → AP & Telangana, Kannada → Karnataka) rather than asked, to keep
  to "at most one or two personalising questions". Ticket count defaults to 2 and seat count to 1; both can be changed by
  saying so at any point.
- Real brand names (operators, cinemas, films, bus companies) are used so the demo reads as Indian; every figure attached to
  them is sample data and is labelled as sample wherever it appears. If that trade-off is not wanted for a public demo,
  replace the names in the three JSON files — no code change is needed.
- No zip was produced this session (the user asked for code only); `onevoice_v0.3.0.zip` still needs to be cut.

### v0.2.2 — 2026-12-12 — Docs only: `CLAUDE.md` and enhancement prompt
**Request (user):** prepare context so the next enhancement (language chooser first; mobile recharge, movie and bus booking added to DTH; real-time prices where possible else demo data; recommendations; more dynamic UI) can be done in one Claude Code session on another machine.
**Added:** `CLAUDE.md` (project context, code map, hard safety rules, language/voice conventions, definition of done) and `ENHANCEMENT_PROMPT.md` (the single prompt to paste). **No application code changed.**
**Not verified:** the prompt has not been run; whether legal live sources exist for mobile tariffs, DTH packs, showtimes or bus availability is unresolved (earlier search found operators must publish mobile plans, but no documented public API was found).

### v0.2.1 — 2026-11-28 — Optional live link: single-container build for Render
**Request (user):** host the app on Render for the hackathon's optional "live link".
**Why a change was needed:** `docker-compose.yml` runs two containers (nginx frontend proxying to `http://backend:8000`), which Render does not run as one service. **`docker-compose.yml` and the frontend/backend Dockerfiles are unchanged**, so the official `docker compose up --build` path is untouched.
**Added/changed:** `Dockerfile.render` (builds the frontend, then one Python image serves both on `$PORT`); `render.yaml` (Blueprint: one free web service, `PAYMENT_MODE=demo`, health check `/health`, **no secrets**); `backend/app/main.py` (if `STATIC_DIR` is set and contains `index.html`, mount the built frontend at `/` — mounted last so `/health` and `/api/*` win; unset in compose); `tests/test_flow.py` (+1 test); README.
**Verified:** backend `pytest` **34/34**; built frontend + backend run together on one port (checked `/`, `/health`, a Kannada conversation turn, and a JS asset all return correctly).
**NOT verified:** `docker build -f Dockerfile.render` was **not run** (no Docker here); the Render deploy itself; cold-start time on Render's free tier.
**Deployment safety:** deploy **without** `SARVAM_API_KEY` or any LLM key — the app has no rate limiting, so a key on a public URL could be used by anyone and spend your credits. Without a key the live link runs in demo mode with the browser's built-in voice; the real Sarvam voice is shown in the demo video. The free tier sleeps when idle, so the first request can be slow.

### v0.2.0 — 2026-11-28 — Regional voice, Kannada, top-pinned payment sheet, shopkeeper plan pitch
**Requests (user, after trying v0.1.1 with Sarvam):** (1) the Telugu voice sounds like a foreign accent that most people can't follow — make it regional; (2) the payment button appears at the bottom and needs scrolling — pop it up at the top; (3) add Kannada for the Bangalore finale; (4) explain plans in detailed Telugu the way a shopkeeper persuades a customer (e.g. "take this 3-month Telugu pack, it has these channels; or if you want HD, take this one, here is the price").

**What I found and changed**
1. **Accent.** *Root cause (mine):* every Telugu reply was Telugu written in Latin letters (`Mee subscriber ID cheppandi`) and sent to Sarvam TTS as `te-IN`. A TTS engine pronounces romanised text with English-style phonetics — that is the "foreign accent". *Fix:* all Telugu/Kannada replies are now written in native script (`agent/copy.py`), and the TTS is given a separate `speech` string in which prices, durations and account IDs are rewritten as native number words (`agent/numbers.py::speechify`, e.g. ₹299 → రెండు వందల తొంభై తొమ్మిది రూపాయలు). The screen still shows digits (`reply`); the voice gets `speech`.
2. **Payment button.** The review/payment cards are now one sheet pinned to the top (`position: sticky`) that drops in when the summary appears, scrolls the page to the top and takes focus; after confirmation the summary shrinks to one line so the payment buttons stay visible on a phone. Also fixed a related cause: the chat used `scrollIntoView`, which scrolled the *whole page* down to the end of the conversation; it now scrolls only inside the chat box. Spoken prompts now say the button is "above/at the top".
3. **Kannada.** New language `kn-en` (Kannada-English): STT/TTS code `kn-IN`, browser-voice `kn-IN`, Kannada-script copy, Kannada keywords in the intent rules (ಹೌದು/ಬೇಡ/ರದ್ದು, ಸನ್ ಡೈರೆಕ್ಟ್, ರೀಚಾರ್ಜ್, ಡೆಮೊ, ತಿಂಗಳ, ಹೆಚ್ ಡಿ) and spoken Kannada number words. Kannada users shop Kannada packs (Udaya, Colors Kannada, Zee Kannada, Star Suvarna ...).
4. **Shopkeeper pitch.** Plan data now has 8 sample plans (Telugu and Kannada; 1 month and 3 months; regular and HD) with sample channel lists in the regional script. On showing plans, the bot says: take this 3-month pack — channels — price — what you save vs month-by-month; or for HD take this — channels — price; or monthly plans X / Y; which one? (`services/pitch.py`). Selecting a plan gives a short pitch for it. Prices, channels and the **saving are computed from `plans.json`, never typed in or written by an LLM**. You can now choose by price, by spoken number words, by ordinal, or by "3 months" / "HD" (it asks the missing half: "regular or HD?", and remembers the first answer).

**Files** — added: `backend/app/agent/numbers.py`, `agent/copy.py`, `services/pitch.py`, `frontend/src/App.test.jsx`, `frontend/src/services/speak.test.js`. Changed: `agent/conversation.py`, `agent/intent.py`, `services/dth_recharge.py`, `data/plans.json`, `models/schemas.py`, `speech/stt.py`, `speech/tts.py`, `api/plans.py`, `main.py`, `tests/test_flow.py`, `frontend/src/{App.jsx,styles.css,services/speak.js,hooks/useVoiceInput.js}`, `components/{PlanCard,RechargeSummary,ConversationView}.jsx`, `vite.config.js`, `package.json` (+vitest/jsdom dev dependencies), README, `.env.example`.

**API changes (spec §9):** `POST /api/conversation/message` response gains `speech` and `region`; `plans[]` gain `months`, `hd`, `region`, `channels`, `saving`; `GET /api/dth/plans` takes an optional `?region=telugu|kannada`; `/api/speech/synthesize` text limit raised 600 → 1500 characters (the pitch is long); language `kn-en` accepted everywhere. The frontend plays long replies in sentence-sized pieces and fetches the next piece while one plays.

**Spec clauses touched:** §2 (Kannada was an optional extension — built at your request; Hindi/Tamil still not built), §5 (language selector has 3 options; plan cards show pack type, channels, saving), §6 (plan data — see deviations), §8 (state machine unchanged; payment rules untouched; amounts still looked up server-side; an LLM may now also return `months`/`hd` flags but still never numbers), §9 (above). **§7 payment logic is unchanged** — only where the payment UI appears.

**Verified:** backend `pytest` **33/33 pass** (19 original, updated for native-script copy, + 14 new: number words round-trip for every plan price, no digits/₹ left in `speech`, pitch is built from data, Kannada end-to-end, Telugu-script and spoken-number input, "3 months" is not read as "third plan", regions never mix, chips only offer real plans, STT/TTS receive `te-IN`/`kn-IN`/`en-IN`, long pitch passes the TTS size limit). Frontend `npm run build` succeeds. Frontend `vitest` **4/4 pass** (jsdom against the live backend): the payment sheet is rendered *above* the chat and `scrollTo(top:0)` is called; demo payment completes inside it; Kannada selects Kannada plans; speech chunking.

**NOT verified — please check these yourself**
- **I cannot hear audio.** Whether the Telugu/Kannada now sounds regional is expected from the fix but *unmeasured*. Listen with a native speaker. If a voice still sounds off, try another `SARVAM_TTS_SPEAKER`.
- **Sarvam `kn-IN`** with your configured TTS/STT model and speaker is untested (no key here); Sarvam's Telugu/Kannada STT may return digits or words — both are handled, but real output was not seen.
- **Real-browser layout.** jsdom cannot judge pixels; the sticky sheet's look on a phone (height, overlap with the keyboard) was not seen. No browser could be installed here.
- **Wording.** All Telugu and Kannada copy was written by an AI model. Have a native Telugu speaker and a native Kannada speaker read it aloud before a public demo (politeness level, idiom, English loanword choices such as హెచ్ డి / ಹೆಚ್ ಡಿ).
- **Docker, UPI on a real device, accessibility audit** — still not run (unchanged from v0.1.x).

### v0.1.1 — 2026-11-27 — Voice input works without a Sarvam key
**Reported problem (user):** tapping/holding the mic gave no microphone-permission prompt and no voice input.
**Root cause (mine):** `App.jsx::onMic` returned early with "Speech service not configured" whenever `SARVAM_API_KEY` was absent, so the browser was never asked for the microphone. The mic is also tap-to-start / tap-to-send, not press-and-hold.
**Changed:**
- `frontend/src/hooks/useVoiceInput.js` — now has two modes: `recorder` (audio → backend → Sarvam, used when STT is configured) and `browser` (the browser's built-in SpeechRecognition, `te-IN` or `en-IN`, used otherwise). Added specific error messages (permission denied, no speech, no mic, offline).
- `frontend/src/App.jsx` — removed the early return; picks mode from `/health`; badge now reads "Speech: Sarvam", "Speech: browser fallback" or "Speech: unavailable - type"; an info banner explains the fallback before the first message.
**Spec clauses touched:** §1.1–1.2 (speech capture and transcript), §3 (no faking live processing — the fallback is labelled, not presented as Sarvam), §11 (mic permission denial).
**Verified:** `npm run build` succeeds. **NOT verified:** I have not run this in a browser; behaviour is untested on your machine.
**Limitations of the fallback:** works only in browsers that expose SpeechRecognition (Chrome, Edge; not Firefox); needs internet; the browser vendor processes the audio; Telugu output is often in Telugu script, and the rule engine only recognises a small set of Telugu-script words (e.g. సన్ డైరెక్ట్, రీఛార్జ్, డెమో, అవును) and digits, not spoken Telugu number words.

### v0.1.0 — 2026-11-27 — Initial build
**Changed:** Created the full project from sections 1–11 of this spec (backend, frontend, Docker, README, tests).
**Files added:** 52 including seven empty `__init__.py` and `package-lock.json` (see "File inventory", which omits those).
**Bugs found by my own tests and fixed before delivery:**
1. A typed ID such as `SD-DEMO-9999` was treated as "use the demo account" because it contains the word "demo". Fix: an explicit ID now takes priority over the word "demo" (`agent/conversation.py::_collect`).
2. The Telugu spelling `kaadu` ("no") was not in the denial list, so `Avunu kaadu` ("yes, no") confirmed. Fix: added `kaadu/kaadhu/kadhu` (`agent/intent.py`).

## Verification status (be sceptical of anything not in the "verified" column)

| Check | Result | How |
|---|---|---|
| Backend unit/flow tests | **33/33 pass** (v0.2.0) | `cd backend && python -m pytest -q` |
| Backend starts and answers with no keys | **Verified** | live `uvicorn` run; `/health` and a conversation turn returned correct JSON |
| Frontend compiles | **Verified** | `npm run build` (Vite) succeeded |
| Frontend UI tests (jsdom, live backend) | **4/4 pass** (v0.2.0) | `VITE_API_BASE=http://localhost:8000 npm test`; checks DOM order/behaviour, not pixels |
| Telugu/Kannada voice sounds regional | **NOT VERIFIED (cannot hear audio)** | needs a native speaker listening to Sarvam output |
| `docker compose up --build` from a fresh clone | **NOT RUN** | No Docker in my build environment. Files are written to spec but unexecuted. §11 requires a friend to run this. |
| UI in a real browser (layout, mic, plan cards, mobile) | **NOT RUN** | I compiled the UI but did not open or screenshot it. |
| Microphone permission denial handling | **Code written, not exercised** | `hooks/useVoiceInput.js` |
| Sarvam STT/TTS live calls | **NOT TESTED by me** | No API key. You reported Telugu working; Kannada (`kn-IN`) and 1500-char/chunked requests are untested. |
| LLM adapter (Anthropic/OpenAI) live calls | **NOT TESTED** | No key. Falls back to rules on any error and labels `engine` accordingly. |
| UPI deep link on a real Android device | **NOT TESTED** | URI building and encoding are unit-tested; launching an app is not. |
| Accessibility / keyboard audit | **NOT DONE** | Focus styles, ARIA labels and reduced-motion are present but unaudited. |

## Requirement traceability

| Spec § | Requirement | Status | Where / note |
|---|---|---|---|
| 1.1–1.2 | Speak request; show recognised text | Partial | With `SARVAM_API_KEY`: mic → `/api/speech/transcribe` (untested live). Without it (v0.1.1): browser SpeechRecognition fallback, labelled. Neither tested in a browser by me. |
| 1.3 | Backend identifies intent/provider/amount/missing details | Done | `agent/intent.py`, `agent/conversation.py` |
| 1.4 | Conversational follow-ups, one at a time | Done | State machine; tested |
| 1.5 | Plans from local mock data | Done | `data/plans.json`, `services/dth_recharge.py` |
| 1.6 | Select plan by voice or text | Done | Text/voice message or tap a plan card (sends a message; backend decides) |
| 1.7 | Read back provider, account, plan, amount | Done | `readback` reply + summary card |
| 1.8 | Explicit confirmation | Done | Spoken "yes" after readback, or Confirm button; ambiguous input rejected (tested) |
| 1.9 | UPI app handoff when valid config exists | Done (untested on device) | `payments/upi.py`, `api/payments.py` |
| 1.10 | Report only what can be verified | Done | `PAYMENT_VERIFIED` is **never** set; see Deviations |
| 1.11 | Labelled simulated payment | Done | "Demo payment successful - no money was transferred" |
| 2 | Scope: Sun Direct only; extras not built | Done | Electricity/shopping and other DTH providers get a "future extension / unsupported" reply. **Kannada built in v0.2.0 at user request**; Hindi/Tamil not built. |
| 3 | Works with no keys; provider adapters; no faking live AI | Done | Adapters in `speech/`, `agent/intent.py`; `/health` and UI badges show what is live |
| 4 | Repo structure | Done with additions | See Deviations |
| 5 | Home screen elements | Done (layout unviewed in a real browser) | Name, tagline, big mic, text input, language selector (Telugu-English default, **Kannada-English (v0.2.0)**, English), transcript, listening/processing/speaking states, cancel/restart. Payment review/buttons pinned to top (v0.2.0) |
| 6 | Mock data, labelled as sample | Done | Fictional accounts `SD-DEMO-1001/1002`; "Sample demo plan" tags |
| 7 | UPI rules (no PIN/OTP, summary first, no invented VPA, `PAYMENT_MODE`) | Done | Default `demo`; `upi_intent` falls back to demo unless VPA format, name and `UPI_MERCHANT_VERIFIED=true` are all set |
| 8 | State machine and 10 safety rules | Done | Rule 10: the LLM only returns intent flags; numbers/IDs come from regex on the user's text; payment code is reachable only via payment endpoints |
| 9 | API endpoints | Done + 2 extra | `/health`, `/api/conversation/message`, `/api/speech/transcribe`, `/api/speech/synthesize`, `/api/dth/plans`, `/api/dth/validate-selection`, `/api/payments/prepare`, `/api/payments/demo`, `/api/payments/{id}`. Extra: `POST /api/payments/{id}/handoff`, `POST /api/payments/{id}/check` |
| 10 | Docker, `.env.example`, `.gitignore`, README | Written, Docker unexecuted | |
| 11 | Testing checklist | See below | |
| 12–13 | Demo video / pitch deck | **Not in scope of this build** | Not produced |

### §11 testing checklist
| Item | Status |
|---|---|
| App starts with no API keys | Verified (live run + tests) |
| Home screen loads desktop/mobile | Compiled only; not viewed |
| Text demo flow works without STT | Verified (tests) |
| Mic permission denial handled | Code only |
| Telugu-English transcript shown when STT configured | Not testable without key |
| User can correct a misheard amount | Verified (tests: unknown amount, and mid-confirmation correction) |
| Missing subscriber triggers follow-up | Verified |
| Only valid mock plans shown | Verified |
| Select plan by voice or text | Verified (text); voice path depends on STT |
| Ambiguous confirmation doesn't proceed | Verified (`hmm`, `yes 250 not 299`, `maybe later`, `Avunu kaadu`) |
| Cancel before payment | Verified |
| Demo payment visibly labelled | Verified |
| UPI handoff only with valid config | Verified |
| Opening UPI app not reported as success | Verified (status stays `PAYMENT_PENDING`) |
| Never marked successful without trusted verification | Verified (`PAYMENT_VERIFIED` unreachable) |
| No OTP/UPI PIN requested or stored | Verified by inspection (no such fields or prompts exist) |
| Docker Compose from fresh clone | **Not run** |

## Deviations from the spec and known limitations
1. **Added files** not in the suggested tree: `backend/app/api/speech.py` (needed for the speech endpoints), `backend/app/payments/store.py`, `backend/app/config.py`, `frontend/nginx.conf`, `backend/tests/test_flow.py`.
2. **Two extra endpoints** (`/handoff`, `/check`) to record "UPI app launched" and "status check" without ever claiming success.
3. **Spoken confirmation does not execute payment.** A spoken "yes" only marks the order confirmed; the user must still tap **Run demo payment** / **Pay with UPI app**. Chosen deliberately for safety; a voice-only payment trigger can be added if you want it.
4. **`PAYMENT_VERIFIED` and `RECHARGE_PENDING` states exist in the vocabulary but are unreachable** — no payment gateway or authorised DTH recharge integration exists, so the app can never claim a real payment or recharge.
5. **Browser voice fallback:** if Sarvam TTS isn't configured, replies are spoken with the browser's built-in `speechSynthesis` (not a pretend-Sarvam voice). Telugu quality depends on the device; users can mute.
6. **(Partly superseded by v0.2.0 — see 11.)** **Telugu understanding is limited:** rules handle Latin-script code-mixed text (as in the spec's examples) plus a small set of Telugu-script words. Spoken-out Telugu number words (e.g. "రెండు వందల యాభై") are **not** parsed into amounts; digits are.
7. **STT language hint:** Telugu-English uses `te-IN`, English uses `en-IN`. Code-mixed accuracy is unmeasured.
8. **State is in memory** (sessions and demo transactions are lost on backend restart). Acceptable for a prototype; no database was added.
9. **(Superseded by v0.2.0: replies are now in native script.)** **Replies are Telugu written in Latin script** (matching the spec's examples). Sarvam's pronunciation of romanised Telugu is untested.
10. **(Superseded by v0.2.0.)** Plan data was only two plans (SD250, SD299), exactly as in the spec example.
11. **v0.2.0 plan data deviates from the spec's example JSON.** Eight plans (4 Telugu: SD250, SD299, SD699, SD849; 4 Kannada: SDK275, SDK329, SDK779, SDK929). `SD250`/`SD299` keep their ids and prices but are renamed "Demo Telugu Value Pack" / "Demo Telugu Family HD Pack" (the spec's "Demo Value Pack"/"Demo Family Pack") and extended with `months`, `region`, `hd`, `channels`. All are sample data; **channel names are real channel names used only as an illustrative sample list** — they are not a claim about Sun Direct's real packs or prices, and the UI/spoken intro say so. Do not present them as live offers in the pitch.
12. **Telugu/Kannada understanding (v0.2.0):** rules now handle Telugu and Kannada script, Latin-script code-mixed text, spoken number words for amounts 100–999 in both scripts, and "N months"/"HD" preferences. Not handled: Latin-spelled spoken number words (e.g. "rendu vandala yabhai"), amounts outside 100–999, other durations (only 1 and 3 months exist).
13. **UI chrome is still English** (buttons such as "Run demo payment", summary labels, status banners). Only the conversation, chips and plan content are localised. Spoken prompts refer to buttons by their meaning, not their exact English label.
14. **English mode shops Telugu packs by default**; saying "Kannada" in English mode switches to Kannada packs (and "Telugu" switches back).
15. **Long replies are spoken in sentence-sized pieces** (up to ~380 characters each, next piece pre-fetched), so there can be a short gap between pieces. If Sarvam TTS fails, the browser voice speaks instead; a `kn-IN` browser voice may not exist on every device.
16. **Bot text/chips are AI-written Telugu/Kannada** pending native-speaker review (see v0.2.0 "NOT verified").

## File inventory (v0.1.0; v0.2.0 adds `backend/app/agent/{numbers,copy}.py`, `backend/app/services/pitch.py`, `frontend/src/App.test.jsx`, `frontend/src/services/speak.test.js`)
```
.env.example  .gitignore  README.md  docker-compose.yml  OneVoice_Round2_Build_Spec.md
backend/  Dockerfile  requirements.txt  tests/test_flow.py
  app/  main.py  config.py
    api/ conversation.py plans.py speech.py payments.py
    agent/ intent.py conversation.py
    speech/ stt.py tts.py
    services/ router.py dth_recharge.py
    payments/ upi.py demo_payment.py store.py
    data/ plans.json subscribers.json
    models/ schemas.py
frontend/  Dockerfile nginx.conf package.json package-lock.json vite.config.js index.html
  src/ main.jsx App.jsx styles.css
    components/ VoiceButton TextComposer ConversationView PlanCard RechargeSummary PaymentOptions StatusMessage (.jsx)
    hooks/ useVoiceInput.js    services/ api.js speak.js
```

## How to keep this log honest
Each future change gets a new entry above the newest one with: what changed, files touched, spec clauses affected, how it was verified, and what remains unverified.
