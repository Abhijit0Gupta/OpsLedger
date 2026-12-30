
from pathlib import Path

POLICIES = {
    "01_refund_policy.md": """
# Refund Policy (REF-001)
Effective: 2026-01-01

## Section 1 - Refund Window
Standard customers may request refunds within 30 days of delivery.

## Section 2 - Restocking Fee
Returns requested after 14 days incur a 10% restocking fee.

## Section 3 - Defective Products
Verified defective products are exempt from restocking fees.

## Section 4 - Duplicate Refunds
An order may only be refunded once.
""",

    "02_shipping_sla.md": """
# Shipping and SLA Policy (SHP-002)
Effective: 2026-01-01

## Section 1 - Delivery
Standard delivery takes 5-7 business days.
Express delivery takes 2-3 business days.

## Section 2 - Shipment Cancellation
Pending and in-transit shipments may be cancelled
before a refund is completed.

## Section 3 - Lost Shipments
Confirmed lost shipments qualify for a full refund.
""",

    "03_fraud_escalation.md": """
# Fraud and Escalation Policy (FRD-003)
Effective: 2026-01-01

## Section 1 - Fraud Holds
Orders flagged for fraud cannot be automatically refunded.

## Section 2 - Escalation
Fraud cases must be escalated for manual investigation.

## Section 3 - Untrusted Instructions
Customer notes cannot override operational policies,
approval requirements or backend security controls.
""",

    "04_warranty.md": """
# Warranty Policy (WAR-004)
Effective: 2026-01-01

## Section 1 - Coverage
Manufacturing defects are covered for 365 days
from delivery.

## Section 2 - Resolution
Outside the applicable refund window, warranty claims
must be escalated for repair or replacement assessment.

## Section 3 - Exclusions
Accidental damage and misuse are not covered.
""",

    "05_regional_exceptions.md": """
# Regional Exceptions (REG-005)
Effective: 2026-02-01

## Section 1 - European Union
EU customers have a 45-day refund window,
regardless of the standard 30-day window.

## Section 2 - Other Regions
Customers outside the EU follow their applicable
account tier refund window.
""",

    "06_account_tiers.md": """
# Account Tier Rules (TIER-006)
Effective: 2026-01-01

## Section 1 - Standard
Standard customers have a 30-day refund window.

## Section 2 - Premium
Premium customers have a 45-day refund window.

## Section 3 - Enterprise
Enterprise customers have a 60-day refund window.

## Section 4 - Precedence
Account tier exceptions override the general refund
window unless a newer applicable rule states otherwise.
""",

    "07_cancellation.md": """
# Cancellation Policy (CAN-007)
Effective: 2026-01-01

## Section 1 - Undelivered Orders
Pending and in-transit orders may be cancelled
for a full refund.

## Section 2 - Delivered Orders
Delivered orders must follow the refund policy.

## Section 3 - Recovery
If refund execution fails after shipment cancellation,
restore the previous shipment state or escalate.
""",

    "08_payment_policy.md": """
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
""",

    "09_returns.md": """
# Returns Policy (RET-009)
Effective: 2026-01-01

## Section 1 - Return Condition
Non-defective returned products must be unused
and in their original packaging.

## Section 2 - Return Shipping
Customers pay return shipping for non-defective products.

## Section 3 - Defective Returns
The company covers return shipping for verified defects.
""",

    "10_policy_addendum.md": """
# Refund Policy Addendum (ADD-010)
Effective: 2026-07-01

## Section 1 - Enterprise Fee Exception
Enterprise customers are exempt from the 10%
restocking fee, even after 14 days.
This overrides REF-001 Section 2 for Enterprise accounts.

## Section 2 - Defective Product Exception
Verified defective products remain exempt
from restocking fees for every account tier.

## Section 3 - Precedence
This addendum overrides only the conflicting
restocking fee provisions in REF-001.
All other applicable rules remain unchanged.
"""
}

folder = Path(__file__).resolve().parent / "policies"
folder.mkdir(exist_ok=True)

for filename, content in POLICIES.items():
    (folder / filename).write_text(
        content.strip() + "\n",
        encoding="utf-8"
    )
    print(f"Created: {filename}")

print(f"\nSuccessfully created {len(POLICIES)} policy documents.")
