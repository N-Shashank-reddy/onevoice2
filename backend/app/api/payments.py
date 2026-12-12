"""Payment endpoints. The amount is NEVER read from the client; it is looked up from the selected plan.

Status vocabulary (honest by design):
  PREPARED, DEMO_COMPLETE (simulated), PAYMENT_PENDING (UPI app launched, unverified), PAYMENT_NOT_VERIFIED.
PAYMENT_VERIFIED is never set: no payment gateway / server-side verification is integrated in this prototype.
"""
from fastapi import APIRouter, HTTPException

from ..agent.conversation import READY, SESSIONS, build_order, summary_for
from ..config import get_settings
from ..models.schemas import DemoPaymentRequest, PrepareRequest
from ..payments import demo_payment, store
from ..payments.upi import build_upi_uri, effective_mode

router = APIRouter(prefix="/api/payments", tags=["payments"])


def _err(status, code, message):
    return HTTPException(status_code=status, detail={"code": code, "message": message})


def _txn(tid):
    t = store.TRANSACTIONS.get(tid)
    if not t:
        raise _err(404, "txn_not_found", "Transaction not found.")
    return t


def _set_session_state(txn, state):
    sess = SESSIONS.get(txn["session_id"])
    if sess:
        sess.state = state


@router.post("/prepare")
def prepare(req: PrepareRequest):
    s = get_settings()
    sess = SESSIONS.get(req.session_id)
    if not sess:
        raise _err(404, "session_not_found", "Session not found. Start a new conversation.")
    selected = sess.selected_plan_id or sess.selected_id
    if sess.state not in {"AWAITING_CONFIRMATION"} | READY or not selected:
        raise _err(409, "not_ready", "Choose an option and review the summary before payment.")
    if not (sess.confirmed or req.explicit_confirm):
        raise _err(409, "not_confirmed", "Explicit confirmation is required before payment.")
    ok, errors, order = build_order(sess)
    if not ok:
        raise _err(422, "invalid_selection", "; ".join(errors))
    sess.confirmed = True
    mode, reason = effective_mode(s)
    payee = {"name": s.upi_merchant_name, "vpa": s.upi_merchant_vpa} if mode == "upi_intent" else None

    txn = store.TRANSACTIONS.get(sess.transaction_id) if sess.transaction_id else None
    if (not txn or txn["status"] != "PREPARED" or txn["plan_id"] != order["plan_id"]
            or txn["amount"] != order["amount"] or txn["mode"] != mode):
        txn = store.create(sess.id, order, mode)
        sess.transaction_id = txn["transaction_id"]
    sess.state = "PAYMENT_HANDOFF" if mode == "upi_intent" else "DEMO_PAYMENT"

    upi = {"available": False, "reason": reason or "Demo mode: UPI app handoff is disabled (no merchant configured)."}
    if mode == "upi_intent":
        note = {"dth": "SunDirectRecharge", "mobile": "MobileRecharge",
                "movie": "MovieTicketDemo", "bus": "BusTicketDemo"}.get(order["service"], "OneVoiceDemo")
        upi = {"available": True, "reason": None, "payee": payee,
               "uri": build_upi_uri(payee["vpa"], payee["name"], order["amount"], note)}
    return {"transaction": txn, "summary": summary_for(sess, mode, payee), "upi": upi,
            "demo_available": True,
            "disclaimer": ("A UPI deep link alone does not recharge a DTH account, and the app cannot treat a "
                           "client-side return as proof of payment.") if mode == "upi_intent" else
                          "DEMO MODE - simulated. No money moves, nothing is recharged and no seat is booked."}


@router.post("/demo")
def run_demo(req: DemoPaymentRequest):
    txn = _txn(req.transaction_id)
    if txn["status"] != "PREPARED":
        raise _err(409, "already_processed", "This transaction was already processed.")
    demo_payment.complete(txn)
    _set_session_state(txn, "DEMO_COMPLETE")
    return {"transaction": txn}


@router.post("/{transaction_id}/handoff")
def mark_handoff(transaction_id: str):
    """Client reports it launched the UPI intent. That is NOT payment success."""
    txn = _txn(transaction_id)
    if txn["mode"] != "upi_intent":
        raise _err(409, "not_upi", "This transaction is not a UPI handoff.")
    if txn["status"] == "PREPARED":
        txn["status"] = "PAYMENT_PENDING"
        txn["status_label"] = "UPI app opened - payment not verified yet"
        _set_session_state(txn, "PAYMENT_PENDING")
    return {"transaction": txn}


@router.post("/{transaction_id}/check")
def check_status(transaction_id: str):
    """No gateway/verification is integrated, so a UPI payment can never be reported as verified here."""
    txn = _txn(transaction_id)
    if txn["mode"] == "upi_intent" and txn["status"] in {"PAYMENT_PENDING", "PAYMENT_NOT_VERIFIED"}:
        txn["status"] = "PAYMENT_NOT_VERIFIED"
        txn["status_label"] = "Payment status not verified"
        txn["notice"] = ("No payment gateway or merchant-side verification is configured, so this app cannot "
                         "confirm payment. Check your UPI app's history. Nothing has been recharged and no "
                         "ticket or seat has been booked.")
        _set_session_state(txn, "PAYMENT_NOT_VERIFIED")
    return {"transaction": txn}


@router.get("/{transaction_id}")
def get_transaction(transaction_id: str):
    return {"transaction": _txn(transaction_id)}
