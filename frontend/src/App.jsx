import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import ConversationView from "./components/ConversationView.jsx";
import DetailChips from "./components/DetailChips.jsx";
import LanguageChooser from "./components/LanguageChooser.jsx";
import OptionCard from "./components/OptionCard.jsx";
import OrderSummary from "./components/OrderSummary.jsx";
import PaymentOptions from "./components/PaymentOptions.jsx";
import ServiceCards from "./components/ServiceCards.jsx";
import StatusMessage from "./components/StatusMessage.jsx";
import StepProgress from "./components/StepProgress.jsx";
import TextComposer from "./components/TextComposer.jsx";
import VoiceButton from "./components/VoiceButton.jsx";
import { browserRecognitionSupported, useVoiceInput } from "./hooks/useVoiceInput.js";
import * as api from "./services/api.js";
import { speak, stopSpeaking, unlockAudio } from "./services/speak.js";

const READY = ["DEMO_PAYMENT", "PAYMENT_HANDOFF"];
const LANG_KEY = "onevoice.language";
const LANG_LABEL = { "te-en": "తెలుగు", "kn-en": "ಕನ್ನಡ", en: "English" };
const ACCENT_FALLBACK = "#0d6e6e";

export default function App() {
  const [lang, setLang] = useState(() => {
    try { return localStorage.getItem(LANG_KEY) || null; } catch { return null; }
  });
  const [chooserOpen, setChooserOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const [catalogue, setCatalogue] = useState(null);
  const [messages, setMessages] = useState([]);
  const [turn, setTurn] = useState(null);
  const [payment, setPayment] = useState(null);
  const [txn, setTxn] = useState(null);
  const [busy, setBusy] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [muted, setMuted] = useState(false);
  const [notice, setNotice] = useState(null);
  const [draft, setDraft] = useState("");
  const sid = useRef(null);
  const sheet = useRef(null);
  const langRef = useRef(lang);
  langRef.current = lang;

  useEffect(() => {
    // first tap anywhere primes audio for mobile browsers (typed messages and chips included)
    const prime = () => unlockAudio();
    document.addEventListener("click", prime, { once: true, capture: true });
    document.addEventListener("touchend", prime, { once: true, capture: true });
    return () => { document.removeEventListener("click", prime, true); document.removeEventListener("touchend", prime, true); };
  }, []);

  useEffect(() => {
    api.getHealth().then(setHealth).catch(() => setNotice({ kind: "error", text: "Cannot reach the OneVoice server. Start the backend, then reload." }));
  }, []);

  const caps = health?.capabilities;
  const ttsLive = !!caps?.tts.configured;
  const sttLive = !!caps?.stt.configured;

  const say = useCallback(async (text) => {
    if (muted || !text) return;
    setSpeaking(true);
    const via = await speak(text, langRef.current, ttsLive, () => setSpeaking(false));
    if (via === "none") setSpeaking(false);
  }, [muted, ttsLive]);

  // --- language -------------------------------------------------------------------------------------------
  const chooseLanguage = useCallback(async (id) => {
    const changing = lang && lang !== id;
    setLang(id);
    langRef.current = id;
    try { localStorage.setItem(LANG_KEY, id); } catch { /* private mode: just don't remember it */ }
    setChooserOpen(false);
    stopSpeaking();
    if (changing) { sid.current = null; setMessages([]); setTurn(null); setPayment(null); setTxn(null); }
    try {
      const cat = await api.getServices(id);
      setCatalogue(cat);
      setMessages((m) => (m.length ? m : [{ role: "bot", text: cat.greeting.reply }]));
      say(cat.greeting.speech || cat.greeting.reply);
    } catch (e) {
      setNotice({ kind: "error", text: e.message });
    }
  }, [lang, say]);

  useEffect(() => {  // a remembered language still needs the service cards and the spoken greeting
    if (lang && !catalogue) {
      api.getServices(lang).then((cat) => {
        setCatalogue(cat);
        setMessages((m) => (m.length ? m : [{ role: "bot", text: cat.greeting.reply }]));
      }).catch(() => {});
    }
  }, [lang, catalogue]);

  // --- conversation ---------------------------------------------------------------------------------------
  const preparePay = async (explicit) => {
    try {
      const p = await api.preparePayment(sid.current, explicit);
      setPayment(p);
      setTxn(p.transaction);
      setTurn((t) => (t ? { ...t, confirmed: true, state: p.transaction.mode === "upi_intent" ? "PAYMENT_HANDOFF" : "DEMO_PAYMENT" } : t));
    } catch (e) {
      setNotice({ kind: "error", text: e.message });
    }
  };

  const send = useCallback(async (text, voice = false) => {
    if (!text?.trim()) return;
    setNotice(null);
    setDraft("");
    stopSpeaking();
    setMessages((m) => [...m, { role: "user", text, voice }]);
    setBusy(true);
    try {
      const r = await api.sendMessage({ session_id: sid.current, text, language: langRef.current, input_mode: voice ? "voice" : "text" });
      sid.current = r.session_id;
      setTurn(r);
      setMessages((m) => [...m, { role: "bot", text: r.reply }]);
      if (!r.service) { setPayment(null); setTxn(null); }
      if (READY.includes(r.state)) await preparePay(false);
      say(r.speech || r.reply);  // `speech` = native-script wording with amounts as words, so the voice sounds regional
    } catch (e) {
      setNotice({ kind: "error", text: e.message });
    } finally {
      setBusy(false);
    }
  }, [say]); // eslint-disable-line react-hooks/exhaustive-deps

  const onAudio = useCallback(async (blob) => {
    setBusy(true);
    try {
      const { transcript } = await api.transcribe(blob, langRef.current);
      if (!transcript) { setNotice({ kind: "warn", text: "I couldn't make out any words. Please try again, or type." }); setBusy(false); return; }
      setBusy(false);
      await send(transcript, true);
    } catch (e) {
      setBusy(false);
      setNotice({ kind: e.code === "stt_not_configured" ? "warn" : "error", text: e.message });
    }
  }, [send]);

  const onBrowserText = useCallback((t) => send(t, true), [send]);
  // Provider STT (Sarvam) when configured; otherwise the browser's own recognition, clearly labelled as a fallback.
  const sttMode = sttLive ? "recorder" : "browser";
  const voice = useVoiceInput({ onAudio, onText: onBrowserText, mode: sttMode, language: lang || "te-en" });
  const phase = voice.listening ? "listening" : busy ? "processing" : speaking ? "speaking" : "idle";

  const onMic = () => {
    unlockAudio(); // must run inside the tap so mobile browsers allow the spoken reply
    if (phase === "listening") return voice.stop();
    if (phase === "speaking") { stopSpeaking(); setSpeaking(false); return; }
    if (phase === "idle") {
      if (!health) {
        setNotice({ kind: "warn", text: "Still connecting to the OneVoice server. Try again in a moment." });
        return;
      }
      if (!sttLive && !browserRecognitionSupported) {
        setNotice({ kind: "warn", text: "Speech service not configured, and this browser has no built-in speech recognition. Use Chrome or Edge, or type below." });
        return;
      }
      stopSpeaking();
      voice.start();
    }
  };

  const restart = () => {
    voice.cancel();
    stopSpeaking();
    setSpeaking(false);
    sid.current = null;
    setMessages(catalogue ? [{ role: "bot", text: catalogue.greeting.reply }] : []);
    setTurn(null); setPayment(null); setTxn(null); setNotice(null); setDraft("");
  };

  const confirmByButton = async () => { setBusy(true); await preparePay(true); setBusy(false); };

  const act = async (fn) => {
    setBusy(true);
    try {
      const r = await fn();
      setTxn(r.transaction);
      return r;
    } catch (e) {
      setNotice({ kind: "error", text: e.message });
    } finally {
      setBusy(false);
    }
  };
  const onDemo = () => act(() => api.runDemoPayment(txn.transaction_id));
  const onCheck = () => act(() => api.checkPayment(txn.transaction_id));
  const onUpi = async () => {
    const r = await act(() => api.markHandoff(txn.transaction_id));
    if (r) window.location.href = payment.upi.uri;
  };

  // --- derived --------------------------------------------------------------------------------------------
  const services = turn?.services?.length ? turn.services : catalogue?.services || [];
  const steps = turn?.steps?.length ? turn.steps : catalogue?.steps || [];
  const serviceKey = turn?.service || null;
  const accent = useMemo(
    () => (catalogue?.services || []).find((s) => s.key === serviceKey)?.accent || ACCENT_FALLBACK,
    [catalogue, serviceKey]
  );
  const mode = turn?.payment_mode || caps?.payment.effective || "demo";
  const showSummary = turn?.summary && ["AWAITING_CONFIRMATION", ...READY].includes(turn.state);
  const showPay = payment && txn && (READY.includes(turn?.state) || ["DEMO_COMPLETE", "PAYMENT_PENDING", "PAYMENT_NOT_VERIFIED"].includes(turn?.state) || txn.status !== "PREPARED");
  const showSheet = !!(showSummary || showPay);
  const options = turn?.options || [];
  const source = turn?.data_source;

  // When the review / payment buttons appear, pop them up at the top of the screen instead of leaving them below.
  useEffect(() => {
    if (!showSheet) return;
    window.scrollTo({ top: 0, behavior: "smooth" });
    sheet.current?.focus({ preventScroll: true });
  }, [showSheet, turn?.confirmed, txn?.status]);

  if (!lang || chooserOpen) {
    return <LanguageChooser onChoose={chooseLanguage} current={lang} />;
  }

  return (
    <div className="app" style={{ "--accent": accent }}>
      <header className="top">
        <div>
          <h1>OneVoice</h1>
          <p className="tag">Speak naturally. Get things done.</p>
        </div>
        <div className="top-ctl">
          <button type="button" className="btn btn-sm" onClick={() => setChooserOpen(true)} aria-label="Change language">
            {LANG_LABEL[lang]} ▾
          </button>
          <button type="button" className="btn btn-sm" onClick={() => { setMuted(!muted); stopSpeaking(); setSpeaking(false); }} aria-pressed={muted}>
            {muted ? "Voice off" : "Voice on"}
          </button>
        </div>
      </header>

      <div className="badges" aria-label="Service status">
        <span className={`badge ${mode === "demo" ? "badge-demo" : "badge-real"}`}>{mode === "demo" ? "DEMO MODE - no real money" : "UPI handoff enabled"}</span>
        <span className="badge">{source?.source === "live" ? `Live data · as of ${source.as_of}` : "Sample data"}</span>
        {health && <span className="badge">{sttLive ? "Speech: Sarvam" : browserRecognitionSupported ? "Speech: browser fallback" : "Speech: unavailable - type"}</span>}
        {health && <span className="badge">{caps.llm.configured ? "AI: live" : "AI: demo rules"}</span>}
      </div>

      <StepProgress steps={steps} current={turn?.step ?? 0} lang={lang} />

      {showSheet && (
        <div className="paysheet" ref={sheet} tabIndex={-1} role="region" aria-label="Payment" aria-live="polite">
          {showSummary && <OrderSummary summary={turn.summary} confirmed={turn.confirmed} busy={busy} onConfirm={confirmByButton} onChange={() => send("no")} />}
          {showPay && <PaymentOptions payment={payment} txn={txn} busy={busy} onDemo={onDemo} onUpi={onUpi} onCheck={onCheck} />}
        </div>
      )}

      {notice && <StatusMessage kind={notice.kind}>{notice.text}</StatusMessage>}
      {voice.error && <StatusMessage kind="warn">{voice.error}</StatusMessage>}
      {health && !sttLive && browserRecognitionSupported && messages.length < 2 && <StatusMessage kind="info">Voice uses your browser's built-in recognition (Sarvam is not configured). It needs internet and works best in Chrome or Edge. Tap the mic once, speak, and pause.</StatusMessage>}
      {turn?.notices?.map((n, i) => <StatusMessage key={i} kind="info">{n}</StatusMessage>)}

      <main>
        <DetailChips details={turn?.details} lang={lang} />
        <ConversationView messages={messages} busy={busy && !voice.listening} onEdit={setDraft} lang={lang} interim={voice.interim} />

        {!serviceKey && (
          <ServiceCards services={services} lang={lang} busy={busy} activeKey={serviceKey} onPick={(s) => send(s.name)} />
        )}

        {options.length > 0 && (
          <section className="options" aria-label="Options">
            <p className="muted">
              {source?.source === "live"
                ? `Live options from the configured source, as of ${source.as_of}.`
                : "Sample demo options - not live prices or availability. Tap one, or just say what you want."}
            </p>
            {options.map((o) => (
              <OptionCard
                key={o.id}
                option={o}
                lang={lang}
                accent={accent}
                selected={turn.selected_id === o.id}
                best={turn.recommended_id === o.id}
                reason={turn.recommend_reason}
                disabled={busy}
                onSelect={(opt) => send(opt.title)}
              />
            ))}
          </section>
        )}
      </main>

      <footer className="dock">
        {turn?.suggestions?.length > 0 && !busy && (
          <div className="chips" aria-label="Suggested replies">
            {turn.suggestions.map((s) => (
              <button key={s} type="button" className="chip" lang={lang === "te-en" ? "te" : lang === "kn-en" ? "kn" : "en"} onClick={() => send(s)}>{s}</button>
            ))}
          </div>
        )}
        <VoiceButton phase={phase} onClick={onMic} disabled={phase === "processing"} level={voice.level} />
        <TextComposer value={draft} onChange={setDraft} onSend={(t) => send(t)} disabled={busy || voice.listening} />
        <button type="button" className="link restart" onClick={restart}>Cancel and restart</button>
        <p className="muted fine">OneVoice never asks for your UPI PIN, OTP or passwords. Don't share them here.</p>
      </footer>
    </div>
  );
}
