/**
 * One option (a DTH pack, a mobile pack, a showtime, a bus), in the same shape for every service.
 * The recommended one carries a "Best for you" badge and the backend's reason, which is computed from the
 * numbers on the card - never written by a language model.
 */
const BEST = {
  "te-en": "మీకు ఇదే మంచిది",
  "kn-en": "ನಿಮಗೆ ಇದೇ ಒಳ್ಳೆಯದು",
  en: "Best for you",
};
const SAMPLE = {
  "te-en": "శాంపిల్ డెమో డేటా",
  "kn-en": "ಮಾದರಿ ಡೆಮೊ ಡೇಟಾ",
  en: "Sample demo data",
};

export default function OptionCard({ option, lang, selected, best, reason, onSelect, disabled, accent }) {
  const htmlLang = lang === "kn-en" ? "kn" : lang === "en" ? "en" : "te";
  return (
    <button
      type="button"
      className={`opt ${selected ? "is-selected" : ""} ${best ? "is-best" : ""}`}
      style={accent ? { "--accent": accent } : undefined}
      onClick={() => onSelect(option)}
      disabled={disabled}
      aria-pressed={selected}
    >
      {best && <span className="opt-badge" lang={htmlLang}>★ {BEST[lang] || BEST.en}</span>}
      <span className="opt-head">
        <span className="opt-title">{option.title}</span>
        {option.subtitle && <span className="opt-sub" lang={htmlLang}>{option.subtitle}</span>}
      </span>
      <span className="opt-lines" lang={htmlLang}>
        {option.lines?.map((l) => <span key={l}>{l}</span>)}
      </span>
      {best && reason && <span className="opt-why" lang={htmlLang}>{reason}</span>}
      <span className="opt-foot">{SAMPLE[lang] || SAMPLE.en}</span>
    </button>
  );
}
