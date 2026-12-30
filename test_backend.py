
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from database import get_db, temporary_database_path
from database import get_db
from seed_data import seed_database
from tools.schemas import RefundInput
from tools.refund_executor import execute_refund


with temporary_database_path() as db_path:
    seed_database(db_path)

    def request(order_id, amount, approved=True):
        return RefundInput(
            order_id=order_id,
            idempotency_key=uuid4().hex,
            approved=approved,
            expected_amount_paise=amount
        )

    print("\nTEST 1: Approval required")

    denied = execute_refund(
        request("ORD-1001", 900000, False),
        db_path=db_path
    )

    assert denied.status == "rejected"
    print("PASS:", denied.message)

    print("\nTEST 2: Successful refund")

    req = request("ORD-1001", 900000)

    first = execute_refund(req, db_path=db_path)

    assert first.status == "success"
    assert first.amount_paise == 900000
    print("PASS:", first.message)

    print("\nTEST 3: Same idempotency key")

    second = execute_refund(req, db_path=db_path)

    assert second.status == "duplicate"
    assert first.refund_id == second.refund_id
    print("PASS:", second.message)

    print("\nTEST 4: Different key, same order")

    duplicate = execute_refund(
        request("ORD-1001", 900000),
        db_path=db_path
    )

    assert duplicate.status == "duplicate"
    print("PASS:", duplicate.message)

    print("\nTEST 5: Chaos 503")

    recovered = execute_refund(
        request("ORD-1026", 500000),
        chaos_mode=True,
        db_path=db_path
    )

    assert recovered.status == "success"
    assert recovered.retries == 1

    print("PASS:", recovered.message)
    print(recovered.trace)

    print("\nTEST 6: Chaos timeout")

    compensated = execute_refund(
        request("ORD-1027", 500000),
        chaos_mode=True,
        db_path=db_path
    )

    assert compensated.status == "compensated"

    with get_db(db_path) as conn:

        shipment = conn.execute("""
            SELECT status FROM shipments
            WHERE order_id = 'ORD-1027'
        """).fetchone()

        count = conn.execute("""
            SELECT COUNT(*) AS count FROM refunds
            WHERE order_id = 'ORD-1027'
        """).fetchone()["count"]

        assert shipment["status"] == "in_transit"
        assert count == 0

    print("PASS:", compensated.message)
    print(compensated.trace)

    print("\nALL 6 BACKEND CHECKS PASSED")

