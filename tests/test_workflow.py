from concurrent.futures import ThreadPoolExecutor
import unittest

from workflow.__main__ import collect
from workflow.ledger import Invoice, Ledger


class WorkflowTests(unittest.TestCase):
    def test_control_matrix_reproduces(self):
        for row in collect():
            self.assertEqual(row["observed"], row["expected"], row["case"])

    def test_concurrent_distinct_approvals_make_one_state_transition(self):
        ledger = Ledger()
        self.assertEqual(ledger.apply("writer", "demo-001", "submit", 2800, "submit"), (200, "submitted"))
        with ThreadPoolExecutor(max_workers=2) as pool:
            approvals = list(pool.map(
                lambda operation_id: ledger.apply("reviewer", "demo-001", "approve", 2800, operation_id),
                ["approval-1", "approval-2"],
            ))
        self.assertCountEqual(approvals, [(200, "approved"), (409, "state_conflict")])

    def test_invalid_amount_or_unknown_role_cannot_write_state(self):
        ledger = Ledger()
        self.assertEqual(ledger.apply("writer", "demo-001", "submit", True, "id"), (400, "invalid_request"))
        self.assertEqual(ledger.apply("unknown", "demo-001", "submit", 2800, "id"), (403, "role_denied"))
        self.assertEqual(ledger.invoices["demo-001"].state, "draft")


    def test_disallowed_operation_is_denied_before_invoice_validation(self):
        ledger = Ledger()
        for invoice, cents in [("demo-001", 2800), ("demo-001", 2900), ("absent", 2800)]:
            with self.subTest(invoice=invoice, cents=cents):
                decision = ledger.apply("writer", invoice, "approve", cents, "role-check")
                self.assertEqual(decision, (403, "role_denied"))
        self.assertEqual(ledger.invoices["demo-001"].state, "draft")
        self.assertEqual(ledger.receipts, {})

    def test_object_scope_denials_match_missing_invoice(self):
        ledger = Ledger()
        ledger.invoices["reviewer-fixture"] = Invoice("reviewer", 2900, "submitted")
        for actor, operation in [("writer", "submit"), ("reviewer", "approve")]:
            for invoice in ["reviewer-fixture", "absent"]:
                with self.subTest(actor=actor, invoice=invoice):
                    decision = ledger.apply(actor, invoice, operation, 2800, "scope-check")
                    self.assertEqual(decision, (404, "invoice_missing"))
        self.assertEqual(ledger.invoices["reviewer-fixture"].state, "submitted")
        self.assertEqual(ledger.receipts, {})
