export default function StatusMessage({ kind = "info", title, children }) {
  return (
    <div className={`status status-${kind}`} role={kind === "error" ? "alert" : "status"}>
      {title && <strong>{title}</strong>}
      {children && <span>{children}</span>}
    </div>
  );
}
