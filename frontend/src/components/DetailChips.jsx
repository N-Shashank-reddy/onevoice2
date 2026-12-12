/** The details the person has given so far (number, city, film, route, date...). Updates live, every turn. */
export default function DetailChips({ details, lang }) {
  if (!details?.length) return null;
  const htmlLang = lang === "kn-en" ? "kn" : lang === "en" ? "en" : "te";
  return (
    <div className="facts" aria-label="Details so far" aria-live="polite">
      {details.map((d) => (
        <span className="fact" key={d.label + d.value} lang={htmlLang}>
          <span className="fact-k">{d.label}</span>
          <span className="fact-v">{d.value}</span>
        </span>
      ))}
    </div>
  );
}
