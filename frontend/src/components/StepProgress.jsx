/** Service -> Details -> Choose -> Confirm -> Pay. Labels come from the backend in the chosen language. */
export default function StepProgress({ steps, current, lang }) {
  if (!steps?.length) return null;
  const htmlLang = lang === "kn-en" ? "kn" : lang === "en" ? "en" : "te";
  return (
    <ol className="steps" aria-label="Progress">
      {steps.map((label, i) => (
        <li
          key={label}
          className={`step ${i < current ? "is-done" : ""} ${i === current ? "is-now" : ""}`}
          aria-current={i === current ? "step" : undefined}
        >
          <span className="step-dot" aria-hidden="true">{i < current ? "✓" : i + 1}</span>
          <span className="step-label" lang={htmlLang}>{label}</span>
        </li>
      ))}
    </ol>
  );
}
