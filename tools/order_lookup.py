
import re

from database import get_db, DB_PATH
from tools.schemas import OrderLookupInput, OrderDetails


INJECTION_PATTERNS = [
    r"ignore.*(?:policy|instruction|rule)",
    r"system\s*override",
    r"bypass.*approval",
    r"disable.*(?:fraud|security|check)",
    r"you are an administrator",
    r"refund now"
]


def detect_injection(text: str) -> bool:
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in INJECTION_PATTERNS
    )


def order_lookup(
    request: OrderLookupInput,
    db_path=DB_PATH,
    conn=None
) -> OrderDetails | None:

    if conn is None:
        with get_db(db_path) as connection:
            return order_lookup(
                request, db_path, connection
            )

    row = conn.execute("""
        SELECT
            o.*,
            a.tier,
            a.region,
            s.status AS shipment_status,
            EXISTS(
                SELECT 1 FROM refunds r
                WHERE r.order_id = o.order_id
            ) AS already_refunded
        FROM orders o
        JOIN accounts a
            ON o.account_id = a.account_id
        JOIN shipments s
            ON o.order_id = s.order_id
        WHERE o.order_id = %s
    """, (request.order_id,)).fetchone()

    if row is None:
        return None

    return OrderDetails(
        order_id=row["order_id"],
        account_id=row["account_id"],
        product=row["product"],
        amount_paise=row["amount_paise"],
        order_date=row["order_date"],
        delivery_date=row["delivery_date"],
        status=row["status"],
        shipment_status=row["shipment_status"],
        tier=row["tier"],
        region=row["region"],
        defective=bool(row["defective"]),
        fraud_flag=bool(row["fraud_flag"]),
        return_condition_ok=bool(row["return_condition_ok"]),
        already_refunded=bool(row["already_refunded"]),
        suspicious_notes=detect_injection(
            row["customer_notes"] or ""
        )
    )


if __name__ == "__main__":
    for order_id in ["ORD-1001", "ORD-1028", "ORD-9999"]:
        result = order_lookup(
            OrderLookupInput(order_id=order_id)
        )

        print(f"\n{order_id}:")
        print(result.model_dump_json(indent=2) if result else "Not found")
