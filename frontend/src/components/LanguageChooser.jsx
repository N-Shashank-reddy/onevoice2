/**
 * The first screen: pick a language.
 * Telugu and Kannada are the big, primary choices (native script, large tap targets); English is a small
 * secondary link. The labels are written in each language itself, so a person who cannot read the others
 * can still find their own.
 */
const BIG = [
  { id: "te-en", native: "తెలుగు", sub: "తెలుగులో మాట్లాడండి", lang: "te" },
  { id: "kn-en", native: "ಕನ್ನಡ", sub: "ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡಿ", lang: "kn" },
];

export default function LanguageChooser({ onChoose, current }) {
  return (
    <div className="chooser" role="dialog" aria-modal="true" aria-label="Choose your language / భాష ఎంచుకోండి">
      <div className="chooser-inner">
        <p className="chooser-mark" aria-hidden="true">ఓ</p>
        <h1 className="chooser-title">OneVoice</h1>
        <p className="chooser-sub">
          <span lang="te">మీ భాష ఎంచుకోండి</span>
          <span aria-hidden="true"> · </span>
          <span lang="kn">ನಿಮ್ಮ ಭಾಷೆ ಆರಿಸಿ</span>
        </p>

        <div className="lang-grid">
          {BIG.map((l) => (
            <button
              key={l.id}
              type="button"
              className={`lang-big ${current === l.id ? "is-current" : ""}`}
              onClick={() => onChoose(l.id)}
              lang={l.lang}
            >
              <span className="lang-native">{l.native}</span>
              <span className="lang-sub">{l.sub}</span>
            </button>
          ))}
        </div>

        <button type="button" className="lang-small" onClick={() => onChoose("en")} lang="en">
          Continue in English
        </button>
        <p className="chooser-fine">
          Demo app · sample data · no real payment, recharge or booking
        </p>
      </div>
    </div>
  );
}
