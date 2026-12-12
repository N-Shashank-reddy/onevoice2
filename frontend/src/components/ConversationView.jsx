import { useEffect, useRef } from "react";

const HINT = {
  "te-en": "మైక్ నొక్కి మీకు కావలసింది చెప్పండి, లేదా కింద టైప్ చేయండి.",
  "kn-en": "ಮೈಕ್ ಒತ್ತಿ ನಿಮಗೆ ಬೇಕಾದದ್ದು ಹೇಳಿ, ಅಥವಾ ಕೆಳಗೆ ಟೈಪ್ ಮಾಡಿ.",
  en: "Tap the microphone and say what you need, or type below.",
};

export default function ConversationView({ messages, onEdit, busy, lang, interim }) {
  const box = useRef(null);
  const htmlLang = lang === "kn-en" ? "kn" : lang === "en" ? "en" : "te";
  // Scroll only the chat box itself - never the page - so the payment sheet at the top is not pushed out of view.
  useEffect(() => { const b = box.current; if (b) b.scrollTop = b.scrollHeight; }, [messages, busy, interim]);
  const lastVoice = [...messages].map((m, i) => ({ m, i })).reverse().find((x) => x.m.role === "user" && x.m.voice)?.i;

  return (
    <section className="convo" ref={box} aria-label="Conversation" aria-live="polite">
      {messages.length === 0 && !interim && (
        <p className="empty" lang={htmlLang}>{HINT[lang] || HINT.en}</p>
      )}
      {messages.map((m, i) => (
        <div key={i} className={`bubble bubble-${m.role}`}>
          <span className="who">{m.role === "user" ? (m.voice ? "You said" : "You typed") : "OneVoice"}</span>
          <p className="msg" lang={m.role === "user" ? undefined : htmlLang}>{m.text}</p>
          {m.role === "user" && m.voice && i === lastVoice && (
            <button type="button" className="link" onClick={() => onEdit(m.text)}>Not right? Edit and resend</button>
          )}
        </div>
      ))}
      {/* words appearing as they are spoken (browser recognition only) */}
      {interim && (
        <div className="bubble bubble-user bubble-live">
          <span className="who">Listening…</span>
          <p className="msg">{interim}</p>
        </div>
      )}
      {busy && <div className="bubble bubble-bot"><span className="who">OneVoice</span><p className="dots" aria-label="Thinking"><i /><i /><i /></p></div>}
    </section>
  );
}
