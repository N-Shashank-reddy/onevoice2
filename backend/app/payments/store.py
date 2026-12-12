import time
import uuid

TRANSACTIONS: dict = {}
_MAX = 1000


def create(session_id, order: dict, mode: str) -> dict:
    """`order` is built by the backend (agent.conversation.build_order), never by the client."""
    if len(TRANSACTIONS) >= _MAX:
        TRANSACTIONS.pop(next(iter(TRANSACTIONS)))
    tid = "OV-" + uuid.uuid4().hex[:12].upper()
    txn = {
        "transaction_id": tid, "session_id": session_id,
        "service": order.get("service", "dth"), "provider": order["provider"],
        "plan_id": order["plan_id"], "plan_name": order["plan_name"], "amount": order["amount"],
        "account_ref": order["account_ref"], "mode": mode, "status": "PREPARED",
        "status_label": "Prepared - awaiting user action", "verified": False,
        "fulfilled": False, "recharge_executed": False, "created_at": time.time(),
    }
    TRANSACTIONS[tid] = txn
    return txn
