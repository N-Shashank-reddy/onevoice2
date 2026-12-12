export default function TextComposer({ value, onChange, onSend, disabled }) {
  const submit = (e) => {
    e.preventDefault();
    if (value.trim() && !disabled) onSend(value.trim());
  };
  return (
    <div className="composer" role="group" aria-label="Type instead">
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && submit(e)}
        placeholder="Or type here, e.g. Naaku Sun Direct recharge cheyyali"
        aria-label="Type your message"
        maxLength={500}
        disabled={disabled}
      />
      <button type="button" className="btn btn-primary" onClick={submit} disabled={disabled || !value.trim()}>Send</button>
    </div>
  );
}
