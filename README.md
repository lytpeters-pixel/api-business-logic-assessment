# API Business Logic Security Assessment

A deterministic approval workflow for one synthetic invoice. The assessment checks authoritative amounts, the required state order, separation of duties, idempotency, and concurrent decision handling.

## Reproduce

Use Python 3.9 or newer from the repository root. No additional dependencies or services are required.

```sh
python3 -m workflow
python3 -m unittest discover -s tests -v
```

`workflow/ledger.py` holds immutable invoice records and a locked command store. `workflow/__main__.py` runs a fixed sequence and produces [observations](evidence/observations.json). `tests/` checks those cases and verifies that two competing approvals produce one transition.

## State and evidence

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: Owner submits authoritative balance
    Submitted --> Approved: Separate reviewer approves
```

An exact successful retry returns the original receipt. A changed command under the same actor and operation ID conflicts. A distinct operation cannot reapply an already completed transition. In production, receipt storage and the state transition need a shared database transaction and unique constraints. The model has no external payment system, service authentication, persistence, or cross-process locking.

## Provenance

AI-assisted implementation and test execution for Peter Olaitan's portfolio. Peter's independent verification is pending.
