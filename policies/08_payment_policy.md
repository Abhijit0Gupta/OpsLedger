# Payment and Refund Processing (PAY-008)
Effective: 2026-01-01

## Section 1 - Payment Method
Refunds must be issued to the original payment method.

## Section 2 - Processing Time
Completed refunds normally take 5-10 business days
to appear in the customer's account.

## Section 3 - Approval
Every refund requires explicit human confirmation.

## Section 4 - Idempotency
Retries must reuse the same idempotency key.
A completed refund must never be executed again.
