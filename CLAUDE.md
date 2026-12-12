# CLAUDE.md - OneVoice project context

Read this first. It is the source of truth for how this project works and what must never break.

## What this is
OneVoice is a voice-first web app for everyday services, in **Telugu, Kannada** (and English). A person speaks or types; the app
understands the request, asks one question at a time, explains options like a friendly shopkeeper, **advises what is better**, and
asks for explicit confirmation before handing off to payment. It started as a hackathon prototype (Scaler x Wispr Flow, theme
"Everyday Access for All"). As of v0.3.0 it does **four services**: mobile recharge, Sun Direct DTH recharge, movie tickets and
bus tickets - all on sample Indian data, demo/handoff only. `OneVoice_Round2_Build_Spec.md` holds the original spec
and a dated **audit log** (newest entry first) - read it for history, deviations and known gaps.

## Stack
- **Backend:** Python 3.12, FastAPI, `backend/app/`. Tests: `cd backend && python -m pytest -q` (no keys needed).
- **Frontend:** React 18 + Vite, `frontend/src/`. Tests: `VITE_API_BASE=http://localhost:8000 npm test` (needs backend running).
- **Speech:** Sarvam AI STT (`saarika`) + TTS (`bulbul`) via `backend/app/speech/`; falls back to browser speech, then typing.
- **LLM (optional):** `LLM_PROVIDER=none|anthropic|openai` only labels intent. The rule engine works with no LLM.
- **Run:** `docker compose up --build` -> http://localhost:5173 (nginx frontend `5173:80` -> backend `8000`).
- **Hosting:** `Dockerfile.render` + `render.yaml` = one container serving frontend+API (`STATIC_DIR`). Keep it working.

## Map of the code
```
backend/app/
  agent/conversation.py  state machine: handle(session_id, text, language, settings) -> response dict.
                         Language -> service -> details -> options+advice -> confirm -> pay. DTH keeps its own
                         hand-written branch (reference tone); the other three run the generic engine.
  agent/flows.py         one slot-filling Flow per service: required slots, ask/chips, extract, pitch, summary
  agent/slots.py         pulls details out of speech: phone, operator, city, film, route, date, AC/sleeper, counts
  agent/intent.py        rule intent engine (Telugu/Kannada/Latin keywords) + optional LLM adapter
  agent/copy.py          core + DTH wording, tuple order (Telugu, Kannada, English)
  agent/copy_services.py wording for the chooser, the gentle correction, and the mobile/movie/bus flows
  agent/numbers.py       number<->words for Telugu/Kannada up to 99999; speechify() makes the TTS string
  services/catalog.py    the four services as cards: native names, accent colour, icon, progress steps
  services/router.py     which of the four a sentence is about + out-of-scope detection
  services/sources.py    DataSource contract: {items, source: live|sample, as_of, note}; live only via LIVE_*_URL
  services/advisor.py    shared advice maths (cost per day, best-by, runner-up)
  services/dth_recharge.py | mobile_recharge.py | movie_booking.py | bus_booking.py
                         lookup + per-service recommend() rules + option cards + summaries
  services/pitch.py      DTH shopkeeper pitch
  payments/              demo payment, UPI intent builder, in-memory transaction store (service-agnostic)
  api/                   conversation, catalogue (/api/services + per-service), payments, speech
  data/                  plans.json, subscribers.json, mobile_plans.json, movies.json, buses.json
frontend/src/  App.jsx (language gate, layout, pinned payment sheet), components/ (LanguageChooser, ServiceCards,
               StepProgress, DetailChips, OptionCard, OrderSummary, VoiceButton, ConversationView, ...),
               hooks/useVoiceInput.js (interim transcript + mic level), services/{api,speak}.js, styles.css
```

## Hard rules (never break these)
1. **The backend controls every step.** Prices, plans, accounts and totals are looked up in backend data. The LLM may label intent,
   but never sets a price, account, plan or triggers a payment. Never trust an amount from the client or from speech without lookup.
2. **No payment by voice alone.** A button tap (or explicit yes -> button) is required. Never claim success because a UPI app opened
   or the user said "I paid". Demo mode must say: "Demo payment successful - no money was transferred."
3. **Never ask for, store or log** a UPI PIN, OTP, password or card number.
4. **Honest labelling.** Anything not from a verified source is shown and spoken as *sample data*. Live data shows its source and
   "as of" time. Never claim a booking/recharge happened unless a server-verified payment says so. Handoff to a provider's own
   page is allowed and must be described as a handoff.
5. **Starts with no keys and no `.env`.** Missing keys show a "not configured" message, never a crash. Never commit secrets.
   Every new env var goes in `.env.example` with a placeholder and is optional.
6. **Do not scrape** sites whose terms forbid it. Live data only from official/public APIs or open data you are allowed to use;
   otherwise fall back to sample data. Respect robots/terms; cache politely; time-limit every network call.
7. **`docker compose up --build` must keep working** (one command, port 5173, shows the real app, no keys). So must the Render build.
8. **Safety of identity:** the app only handles demo subscribers/accounts unless a real, authorised integration is added.
9. **Movie and bus are demo/handoff only.** Never say a seat is held or a ticket issued. Sample showtimes/fares are labelled as
   sample on the card, in the reply and in the payment summary.

## Language and voice conventions
- Telugu and Kannada replies are written **in native script**, never romanised (romanised text makes TTS sound foreign).
- Every response has `reply` (shown, digits) and `speech` (given to TTS: `speechify()` turns digits and rupee amounts into
  native number words). Add any new numeric words to `numbers.py` (amounts can exceed 999 for mobile/bus/movie - extend it and
  add round-trip tests).
- All strings live in `agent/copy.py` as 3-tuples (Telugu, Kannada, English). No hard-coded user-facing strings elsewhere,
  except plan/channel/place data which carries per-language fields.
- **Tone = friendly shopkeeper**, polite ("అండి"), short sentences, one question at a time, always give tappable chips.
  Reference style: `services/pitch.py` ("Take this 3-month pack, it has these channels, price X, you save Y; or for HD take
  this one"). New services must sound like that, and must *recommend* (see below), not just list.
- Telugu/Kannada copy is AI-written: mark new copy for native-speaker review in the audit log.

## Quality bar for conversations
- Understand code-mixed speech and STT errors; when input is unclear or off-topic, **correct gently** and say what you can do.
- User can always: go back, change a choice, cancel, restart. Never dead-end.
- Recommendations are computed by deterministic rules from data (cost per day, savings, fit to stated need) and explained with the
  numbers. The LLM must not invent figures.

## Testing and definition of done
- Add tests with each feature (backend flow tests per service and language; UI tests for new screens). Keep all existing tests
  passing unless a change is deliberate and noted. Run both suites and `npm run build` before finishing.
- Update `README.md`, `.env.example`, and add a dated **audit log entry** at the top of `OneVoice_Round2_Build_Spec.md`:
  what changed, files, API changes, what was verified, **what was NOT verified**, assumptions, deviations.
- When you change code, also produce the updated spec `.md` and a fresh zip (excluding `node_modules`, `dist`, `__pycache__`).
- You cannot hear audio or see a real phone: never claim voice quality or mobile layout is verified.

## Known limitations (as of v0.3.0)
Sample data for all four services (no permitted live API was found for Indian mobile tariffs, DTH packs, cinema showtimes or
bus availability - see the audit log); real operator, cinema, film and bus-operator *names* are used with **illustrative**
prices and timings; no real recharge or booking; payment is simulated or a UPI handoff (never proof of payment); voice accuracy
unmeasured; Telugu/Kannada copy unreviewed by native speakers; UI chrome mostly English; free-tier hosting sleeps when idle.
