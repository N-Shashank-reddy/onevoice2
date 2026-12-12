DEMO_LABEL = "Demo payment successful - no money was transferred"


def complete(txn: dict) -> dict:
    txn["status"] = "DEMO_COMPLETE"
    txn["status_label"] = DEMO_LABEL
    txn["executed_mode"] = "demo"
    txn["verified"] = False          # a simulation is never "verified"
    txn["recharge_executed"] = False  # no real recharge happened
    txn["fulfilled"] = False          # no ticket was issued and no seat was held either
    txn["notice"] = ("Simulated only. No real payment was made, no recharge was sent and no ticket or seat "
                     "was booked.")
    return txn
