/** The four things OneVoice can do, as friendly cards: icon + native-script name + one line of help. */

function Icon({ name }) {
  const common = { width: 26, height: 26, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.7, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": true };
  if (name === "phone") {
    return (
      <svg {...common}><rect x="6" y="2" width="12" height="20" rx="2.5" /><path d="M10.5 18.5h3" /></svg>
    );
  }
  if (name === "ticket") {
    return (
      <svg {...common}><path d="M3 9V7a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1v2a2.5 2.5 0 0 0 0 5v2a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-2a2.5 2.5 0 0 0 0-5Z" /><path d="M14 6v12" strokeDasharray="2 2.5" /></svg>
    );
  }
  if (name === "bus") {
    return (
      <svg {...common}><rect x="3" y="4" width="18" height="13" rx="2.5" /><path d="M3 10h18M7 21v-2M17 21v-2" /><circle cx="7.5" cy="14.5" r="1.1" fill="currentColor" stroke="none" /><circle cx="16.5" cy="14.5" r="1.1" fill="currentColor" stroke="none" /></svg>
    );
  }
  return ( // dish
    <svg {...common}><path d="M4 20a12 12 0 0 1 12-12" /><circle cx="16.5" cy="7.5" r="2" /><path d="M4 20h5" /></svg>
  );
}

export default function ServiceCards({ services, onPick, lang, busy, activeKey }) {
  if (!services?.length) return null;
  const htmlLang = lang === "kn-en" ? "kn" : lang === "en" ? "en" : "te";
  return (
    <section className="svc-grid" aria-label="What OneVoice can do">
      {services.map((s) => (
        <button
          key={s.key}
          type="button"
          className={`svc ${activeKey === s.key ? "is-active" : ""}`}
          style={{ "--accent": s.accent }}
          onClick={() => onPick(s)}
          disabled={busy}
          lang={htmlLang}
          aria-label={`${s.name} - ${s.name_en}`}
        >
          <span className="svc-ico" aria-hidden="true"><Icon name={s.icon} /></span>
          <span className="svc-txt">
            <strong className="svc-name">{s.name}</strong>
            <span className="svc-tag">{s.tagline}</span>
          </span>
        </button>
      ))}
    </section>
  );
}
