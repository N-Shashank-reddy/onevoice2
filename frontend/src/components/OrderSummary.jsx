import { Fragment } from "react";

/**
 * Review-before-you-pay, for any of the four services. Every line comes from the backend's summary - the
 * client never computes or sends an amount - and the disclosure line always says what will and will not happen.
 */
export default function OrderSummary({ summary, confirmed, onConfirm, onChange, busy }) {
  const demo = summary.mode === "demo";
  const rows = summary.details?.length
    ? summary.details
    : [["Account", summary.account_ref], ["Plan", summary.plan_name]];

  if (confirmed) {  // once confirmed, shrink to one line so the payment buttons stay in view on a phone
    return (
      <section className={`card summary summary-compact ${demo ? "is-demo" : "is-real"}`} aria-label="Payment summary">
        <p className="compact-line"><strong className="amt">₹{summary.amount}</strong> {summary.plan_name} · {summary.account_ref}</p>
        <p className="disclosure">{summary.disclosure}</p>
        <p className="muted">{summary.data_notice}</p>
      </section>
    );
  }
  return (
    <section className={`card summary ${demo ? "is-demo" : "is-real"}`} aria-label="Payment summary">
      <h2>Review before you pay</h2>
      <dl>
        <dt>Service</dt><dd>{summary.service}</dd>
        {rows.map(([k, v]) => (<Fragment key={k}><dt>{k}</dt><dd>{v}</dd></Fragment>))}
        <dt>Amount</dt><dd className="amt">₹{summary.amount}</dd>
        {summary.payee && (<><dt>Pay to</dt><dd>{summary.payee.name} ({summary.payee.vpa})</dd></>)}
      </dl>
      <p className="disclosure">{summary.disclosure}</p>
      <p className="muted">{summary.data_notice}</p>
      <div className="row">
        <button type="button" className="btn btn-primary" onClick={onConfirm} disabled={busy}>Confirm ₹{summary.amount}</button>
        <button type="button" className="btn" onClick={onChange} disabled={busy}>Change</button>
      </div>
    </section>
  );
}
