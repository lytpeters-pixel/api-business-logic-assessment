"""Record a fixed set of expected workflow decisions."""

import json
from .ledger import Ledger


def collect():
    ledger = Ledger()
    inputs = [
        ("approval_before_submission", "reviewer", "approve", 2800, "r1", 409),
        ("approved_balance_required", "writer", "submit", 2700, "w1", 409),
        ("owner_submits", "writer", "submit", 2800, "w1", 200),
        ("owner_cannot_approve", "writer", "approve", 2800, "w2", 403),
        ("independent_reviewer_approves", "reviewer", "approve", 2800, "r1", 200),
        ("exact_retry_returns_same_receipt", "reviewer", "approve", 2800, "r1", 200),
        ("changed_retry_conflicts", "reviewer", "approve", 2100, "r1", 409),
        ("new_operation_cannot_repeat_transition", "reviewer", "approve", 2800, "r2", 409),
    ]
    results = []
    for scenario, actor, command, cents, operation_id, expected in inputs:
        status, reason = ledger.apply(actor, "demo-001", command, cents, operation_id)
        results.append({"case": scenario, "expected": expected, "observed": status, "result": reason})
    return results


if __name__ == "__main__":
    records = collect()
    print(json.dumps(records, indent=2))
    raise SystemExit(int(any(row["observed"] != row["expected"] for row in records)))
