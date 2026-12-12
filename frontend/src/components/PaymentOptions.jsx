import { useEffect, useState } from "react";
import StatusMessage from "./StatusMessage.jsx";

const MOBILE = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);

export default function PaymentOptions({ payment, txn, busy, onDemo, onUpi, onCheck }) {
  const [returned, setReturned] = useState(false);
  const pending = txn?.status === "PAYMENT_PENDING" || txn?.status === "PAYMENT_NOT_VERIFIED";

  // Coming back to the tab is NOT proof of payment; we only prompt a status check.
  useEffect(() => {
    if (!pending) return;
    const h = () => document.visibilityState === "visible" && setReturned(true);
    document.addEventListener("visibilitychange", h);
    return () => document.removeEventListener("visibilitychange", h);
  }, [pending]);

  const done = txn?.status === "DEMO_COMPLETE";
  return (
    <section className="card pay" aria-label="Payment options">
      <h2>Payment</h2>
      {done && (
        <StatusMessage kind="demo" title="Demo payment successful - no money was transferred">
          Simulated only. No real payment was made, nothing was recharged and no ticket or seat was booked.
          Reference {txn.transaction_id}.
        </StatusMessage>
      )}
      {!done && !pending && (
        <>
          <div className="row">
            <button type="button" className="btn btn-primary" onClick={onDemo} disabled={busy}>Run demo payment</button>
            <button type="button" className="btn" onClick={onUpi} disabled={busy || !payment.upi.available || !MOBILE}>Pay with UPI app</button>
          </div>
          <p className="muted">Demo payment is simulated - no real money moves.</p>
          {!payment.upi.available && <StatusMessage kind="info">UPI app handoff is off: {payment.upi.reason}</StatusMessage>}
          {payment.upi.available && !MOBILE && <StatusMessage kind="info">UPI app handoff works on a compatible mobile device. Open OneVoice on your phone to use it.</StatusMessage>}
          <p className="muted">{payment.disclaimer}</p>
        </>
      )}
      {pending && (
        <>
          <StatusMessage kind="pending" title={txn.status_label}>
            {txn.notice || "Finish the payment inside your UPI app. OneVoice cannot see whether it succeeded."}
          </StatusMessage>
          {returned && <StatusMessage kind="info">Welcome back. Coming back to this page does not confirm payment.</StatusMessage>}
          <div className="row">
            <button type="button" className="btn" onClick={onCheck} disabled={busy}>Check status</button>
            <button type="button" className="btn" onClick={onUpi} disabled={busy || !MOBILE}>Try UPI app again</button>
          </div>
          <p className="muted">If no UPI app opened, make sure PhonePe, Google Pay or another UPI app is installed.</p>
        </>
      )}
    </section>
  );
}
