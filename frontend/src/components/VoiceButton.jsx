const LABELS = {
  idle: "Speak to OneVoice",
  listening: "Listening - tap to send",
  processing: "Working on it...",
  speaking: "Speaking - tap to stop",
};
const BARS = [0.45, 0.8, 1, 0.7, 0.5];

/**
 * The mic. While listening it breathes with the real microphone level (`level`, 0..1) and shows a small
 * waveform, so the person can see that they are being heard. Both are suppressed under prefers-reduced-motion
 * by the stylesheet; the state is also announced in text for screen readers.
 */
export default function VoiceButton({ phase, onClick, disabled, level = 0 }) {
  const live = phase === "listening";
  const scale = live ? 1 + Math.min(level, 1) * 0.12 : 1;
  return (
    <div className="voice">
      <button
        type="button"
        className={`mic mic-${phase}`}
        onClick={onClick}
        disabled={disabled}
        aria-label={LABELS[phase]}
        aria-pressed={live}
        style={{ "--level": level, transform: `scale(${scale.toFixed(3)})` }}
      >
        <span className="ring r1" aria-hidden="true" />
        <span className="ring r2" aria-hidden="true" />
        {live ? (
          <span className="wave" aria-hidden="true">
            {BARS.map((b, i) => (
              <i key={i} style={{ height: `${Math.max(14, Math.min(42, 14 + level * 90 * b))}px` }} />
            ))}
          </span>
        ) : (
          <svg viewBox="0 0 24 24" width="38" height="38" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round">
            <rect x="9" y="3" width="6" height="11" rx="3" fill="currentColor" stroke="none" />
            <path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3" />
          </svg>
        )}
      </button>
      <p className="voice-label" aria-live="polite">{LABELS[phase]}</p>
    </div>
  );
}
