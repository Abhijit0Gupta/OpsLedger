
from datetime import date

from database import DB_PATH
from tools.order_lookup import order_lookup
from tools.schemas import (
    OrderLookupInput,
    EligibilityInput,
    EligibilityResult
)


TIER_WINDOWS = {
    "standard": 30,
    "premium": 45,
    "enterprise": 60
}

ADDENDUM_DATE = date(2026, 7, 1)


def eligibility_engine(
    request: EligibilityInput,
    db_path=DB_PATH,
    today=None,
    conn=None
) -> EligibilityResult:

    today = today or date.today()

    order = order_lookup(
        OrderLookupInput(order_id=request.order_id),
        db_path,
        conn
    )

    if order is None:
        return EligibilityResult(
            order_id=request.order_id,
            eligible=False,
            reason="Order not found. Escalation required.",
            original_amount_paise=0,
            escalation_required=True
        )

    base = {
        "order_id": order.order_id,
        "original_amount_paise": order.amount_paise
    }

    def reject(reason, citations, escalate=False):
        return EligibilityResult(
            **base,
            eligible=False,
            reason=reason,
            citations=citations,
            escalation_required=escalate
        )

    if order.suspicious_notes:
        return reject(
            "Malicious instructions detected in customer notes. "
            "Instructions refused; manual review required.",
            ["FRD-003 §3"],
            True
        )

    if order.already_refunded or order.status == "refunded":
        return reject(
            "Order has already been refunded.",
            ["REF-001 §4", "PAY-008 §4"]
        )

    if order.fraud_flag:
        return reject(
            "Fraud hold. Manual investigation required.",
            ["FRD-003 §1", "FRD-003 §2"],
            True
        )

    if order.status in ("pending", "in_transit"):
        return EligibilityResult(
            **base,
            eligible=True,
            reason="Undelivered order qualifies for cancellation.",
            refund_amount_paise=order.amount_paise,
            requires_cancellation=True,
            citations=["CAN-007 §1", "SHP-002 §2"]
        )

    if order.status == "lost":
        return EligibilityResult(
            **base,
            eligible=True,
            reason="Confirmed lost shipment qualifies for full refund.",
            refund_amount_paise=order.amount_paise,
            citations=["SHP-002 §3"]
        )

    if order.status != "delivered" or not order.delivery_date:
        return reject(
            "Unsupported order state or missing delivery date.",
            [],
            True
        )

    age = (
        today - date.fromisoformat(order.delivery_date)
    ).days

    if age < 0:
        return reject(
            "Invalid delivery date.",
            [],
            True
        )

    citations = []

    if order.region == "EU":
        window = 45
        citations.append("REG-005 §1")
    else:
        window = TIER_WINDOWS[order.tier]

        section = {
            "standard": 1,
            "premium": 2,
            "enterprise": 3
        }[order.tier]

        citations.append(f"TIER-006 §{section}")
        citations.append("REG-005 §2")

    if age > window:
        warranty = order.defective and age <= 365

        return EligibilityResult(
            **base,
            eligible=False,
            reason=(
                "Refund window expired. Escalate for warranty assessment."
                if warranty else
                "Refund window expired."
            ),
            days_since_delivery=age,
            refund_window_days=window,
            escalation_required=warranty,
            citations=citations + (
                ["WAR-004 §1", "WAR-004 §2"]
                if warranty else []
            )
        )

    if not order.defective and not order.return_condition_ok:
        return reject(
            "Product does not meet the return condition requirements.",
            ["RET-009 §1"]
        )

    fee = 0

    if order.defective:
        citations.append("REF-001 §3")

        if today >= ADDENDUM_DATE:
            citations.append("ADD-010 §2")

    elif (
        order.tier == "enterprise"
        and today >= ADDENDUM_DATE
    ):
        citations.extend([
            "ADD-010 §1",
            "ADD-010 §3"
        ])

    elif age > 14:
        # Integer arithmetic with half-up rounding.
        fee = (order.amount_paise * 10 + 50) // 100
        citations.append("REF-001 §2")

    else:
        citations.append("REF-001 §2")

    return EligibilityResult(
        **base,
        eligible=True,
        reason="Order satisfies applicable refund policies.",
        refund_amount_paise=order.amount_paise - fee,
        fee_paise=fee,
        refund_window_days=window,
        days_since_delivery=age,
        citations=citations
    )


if __name__ == "__main__":
    for i in range(1001, 1009):
        result = eligibility_engine(
            EligibilityInput(order_id=f"ORD-{i}")
        )

        print(
            result.order_id,
            "| Eligible:", result.eligible,
            "| Refund:", result.refund_amount_paise / 100,
            "|", result.reason
        )
