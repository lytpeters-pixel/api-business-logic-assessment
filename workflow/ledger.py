"""A synthetic approval ledger. Transitions never call payment systems."""

from dataclasses import dataclass
from threading import Lock
from typing import Dict

TRANSITIONS = {
    "submit": ("writer", "draft", "submitted"),
    "approve": ("reviewer", "submitted", "approved"),
}


@dataclass(frozen=True)
class Invoice:
    owner: str
    cents: int
    state: str = "draft"


class Ledger:
    """Serialize each command and record its receipt within the same critical section."""

    def __init__(self):
        self.invoices: Dict[str, Invoice] = {"demo-001": Invoice("writer", 2800)}
        self.receipts = {}
        self.lock = Lock()

    def apply(self, identity, invoice_id, operation, expected_cents, operation_id):
        if (not isinstance(operation_id, str) or not operation_id or len(operation_id) > 48
                or type(expected_cents) is not int or expected_cents <= 0):
            return 400, "invalid_request"
        transition = TRANSITIONS.get(operation) if isinstance(operation, str) else None
        if transition is None or identity != transition[0]:
            return 403, "role_denied"
        _, required, next_state = transition
        requires_owner = operation == "submit"
        key = (identity, operation_id)
        command = (invoice_id, operation, expected_cents)
        with self.lock:
            invoice = self.invoices.get(invoice_id)
            if invoice is None or (invoice.owner == identity) != requires_owner:
                return 404, "invoice_missing"
            previous = self.receipts.get(key)
            if previous is not None:
                return previous[1] if previous[0] == command else (409, "operation_id_conflict")
            if expected_cents != invoice.cents:
                return 409, "balance_conflict"
            if invoice.state != required:
                return 409, "state_conflict"
            result = (200, next_state)
            self.invoices[invoice_id] = Invoice(invoice.owner, invoice.cents, next_state)
            self.receipts[key] = (command, result)
            return result
