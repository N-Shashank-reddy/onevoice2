# How to use
1. Put the project folder on the other computer, open a terminal inside it, run `claude` (Claude Code). It reads `CLAUDE.md` itself.
2. Run `git init && git add . && git commit -m baseline` if the folder is not a git repo yet (so every phase can be a checkpoint).
3. Paste everything under the line below as your first message. Do not add anything else.
4. If the chat gets long, Claude Code can compact it; the prompt tells it to commit after each phase so nothing is lost.

---------------------------------------------------------------------------------------------------------

Read `CLAUDE.md` and `OneVoice_Round2_Build_Spec.md` (especially the newest audit-log entries), then read the existing code, starting with
`backend/app/agent/conversation.py`, `agent/copy.py`, `services/pitch.py`, `agent/numbers.py` and `frontend/src/App.jsx`.
The current DTH recharge flow is the **reference** for how every new service must speak and behave.

## Goal
Upgrade OneVoice from a single-service prototype into a multi-service voice assistant, finished in this one session:

1. **Language chooser first.** The first screen asks the user to choose their language: Telugu and Kannada as large, prominent
   choices (native-script labels, tappable and speakable), English as a small secondary option. The choice is remembered,
   greets the user in that language (spoken too), and can be changed later from a header control.
2. **Four services**, all through the same voice layer: **DTH recharge** (exists), **mobile recharge**, **movie booking**,
   **bus booking**. After the language choice, show the four as friendly cards (icon + native-script name) and also accept
   speech like "mobile recharge cheyyali" / "ಬಸ್ ಟಿಕೆಟ್ ಬೇಕು".
3. **Gentle correction for anything else.** If the user asks for something outside these four (or the speech is unclear / mis-heard),
   reply kindly in their language, say what you *can* do, and show the four cards again. Never dead-end or reply with a bare error.
4. **Advice, not just explanation.** Like the current DTH pitch, but it must also *recommend what is better for this user and say
   why*, using numbers from the data. Ask at most one or two short questions to personalise, e.g.
   - mobile: how they use it (lots of data / mostly calls / OTT) and for how long -> compare cost per day, data per day, validity, benefits;
   - DTH: regular vs HD, 1 vs 3 months, savings (already partly done - extend it with a clear "I suggest ...");
   - movie: city, movie, language, preferred time/budget/format -> suggest a showtime and why (time, price, format);
   - bus: from/to/date, then AC vs non-AC, seater vs sleeper, departure window -> suggest the best by price/duration/comfort.
   The user may ask for the recommendation first and finalise later ("which is better?", "చివరికి ఏది తీసుకోమంటారు?") and can
   always change their mind. Recommendations are computed by deterministic rule code, never invented by the LLM.
5. **Real-time data where legally possible, otherwise demo data.** Design a small `PlanSource`/`DataSource` interface per service that
   returns `{items, source: "live"|"sample", as_of, note}`. Try live data only from an official/public API or open dataset whose terms
   allow it (investigate honestly what exists for mobile tariffs by operator + circle, DTH packs, cinema showtimes, bus
   availability; do NOT scrape sites that forbid it; no keys committed; short timeouts; cache). If no permitted live source exists
   for a service, ship good **sample data** and make the UI and the spoken reply say so ("sample data", and "live prices as of ..."
   only when truly live). Make the source switchable by env vars (optional, in `.env.example`) and fall back to sample on any error.
   Document in the audit log exactly which live sources you tried, what you found, and why you used or skipped each.
6. **Beautiful, dynamic UI** (mobile-first, works in Telugu/Kannada fonts, respects `prefers-reduced-motion`, accessible):
   - a polished visual system: per-service accent colour + icon, consistent cards, smooth transitions, good spacing;
   - the UI **reacts while the user speaks**: live transcript as words arrive, animated mic with a level/waveform, a clear
     listening / thinking / speaking state, and a step progress indicator (e.g. Service -> Details -> Choose -> Confirm -> Pay);
   - details the user has already given appear as chips that update live (operator, circle, city, movie, date, from/to);
   - option cards update as filters change; the **recommended** one gets a clear "Best for you" badge with the reason shown;
   - keep the review/payment sheet pinned at the top when it appears (existing behaviour) and keep chat scrolling inside its box;
   - keep the UI usable when speech is unavailable (typing + chips always work).
7. **Friendly conversations everywhere.** One question at a time, short polite sentences in native script, a shopkeeper tone like the
   current DTH pitch, always tappable chips, ability to go back / change / cancel / restart, readback and explicit confirmation
   before any handoff, and clear spoken numbers (extend `numbers.py` to 4-5 digit amounts in Telugu and Kannada with round-trip tests).

## Constraints (from CLAUDE.md - restate in your plan and obey)
- The backend decides everything; the LLM only labels intent. No payment without a button tap. Demo payments stay clearly labelled.
- **Movie and bus booking are demo/handoff only** unless a legal data/booking source is found: never claim a seat is booked or a
  recharge done; describe it as "sample" or as a handoff to the provider's own page.
- Never ask for or store PIN/OTP/passwords. App starts with no keys and no `.env`. `docker compose up --build` and the Render build
  (`Dockerfile.render`) must still work. Keep dependencies light.
- Telugu/Kannada copy goes in `agent/copy.py` (or per-service copy modules following the same 3-language tuple pattern) in
  native script, with a separate `speech` string via `speechify()`.

## How to work (important)
- **First write a short plan** (architecture for a service-generic session/state machine with `service` + slots; data layer;
  advisory engine; UI components; test plan) into `PLAN.md`, then execute without stopping to ask me questions. Make sensible
  decisions, record assumptions in the audit log, and ask only if truly blocked.
- Work in **phases and `git commit` after each**: (1) service-generic conversation core + language chooser + service router +
  correction, keeping DTH behaviour intact; (2) data-source layer + sample data for the four services + live-source attempts;
  (3) mobile recharge flow + advisory; (4) movie flow + advisory; (5) bus flow + advisory; (6) dynamic UI and visual polish;
  (7) tests, docs, final checks.
- Existing tests may be updated only where behaviour deliberately changes; explain each such change. Add backend flow tests for every
  service in Telugu and Kannada, advisory-rule unit tests, data-source fallback tests (live failure -> sample), number-word
  round-trips, and UI tests for the language chooser, service cards, live transcript chips, the recommended badge and the pinned
  payment sheet. Run `cd backend && python -m pytest -q`, start the backend and run the frontend `npm test`, and run
  `npm run build` before finishing. Fix failures; do not weaken tests to pass.
- If Docker is available, run `docker compose up --build` and verify `http://localhost:5173` loads and a full flow works with no keys; also
  build `Dockerfile.render`. If not available, say so.

## Final deliverables
1. Working code in the repo, with `README.md` and `.env.example` updated (new vars optional, placeholders only).
2. A new dated audit-log entry at the top of `OneVoice_Round2_Build_Spec.md`: what changed, files added/changed, API changes,
   what was verified (with test counts), **what was NOT verified** (audio quality, real-phone layout, live-source reliability,
   native-speaker review of Telugu/Kannada copy, Docker if not run), assumptions and deviations.
3. Update `CLAUDE.md` (stack, map, limitations) so it stays accurate.
4. A fresh zip of the project (exclude `node_modules`, `dist`, `__pycache__`, `.pytest_cache`) named `onevoice_v0.3.0.zip`
   one level above the project folder, plus a summary message listing: what works, what is sample vs live per service, and what I
   must check by hand.
Do not claim anything you could not verify. You cannot hear audio or see a real phone - say so.
