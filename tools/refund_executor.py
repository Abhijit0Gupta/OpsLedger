
import time
import json
from uuid import uuid4
from datetime import datetime, timezone

from database import get_db, DB_PATH
from tools.schemas import (
    RefundInput,
    RefundResult,
    EligibilityInput,
    ExecutionTiming
)
from tools.eligibility import eligibility_engine


MAX_ATTEMPTS = 3

CHAOS_503_ORDER = "ORD-1026"
CHAOS_TIMEOUT_ORDER = "ORD-1027"


class TemporaryServiceError(Exception):
    pass


def execute_refund(
    request: RefundInput,
    chaos_mode: bool = False,
    db_path=DB_PATH
) -> RefundResult:

    trace = []
    timings = []
    retries = 0

    def record_timing(step, started, attempt=None):

        timings.append(
            ExecutionTiming(
                step=step,
                duration_ms=round(
                    (time.perf_counter() - started) * 1000,
                    3
                ),
                attempt=attempt
            )
        )

    def result(status, message, **kwargs):
        return RefundResult(
            order_id=request.order_id,
            status=status,
            message=message,
            retries=retries,
            trace=trace.copy(),
            timings=timings.copy(),
            **kwargs
        )

    if not request.approved:
        return result(
            "rejected",
            "Explicit human approval is required."
        )

    with get_db(db_path) as conn:

        # Prevent concurrent refund operations.
        lock_started = time.perf_counter()

        conn.execute(
            "LOCK TABLE refunds IN SHARE ROW EXCLUSIVE MODE"
        )

        record_timing("database_lock", lock_started)

        def audit(event, details):
            conn.execute("""
                INSERT INTO audit_logs (
                    order_id, event, details
                )
                VALUES (%s, %s, %s)
            """, (
                request.order_id,
                event,
                json.dumps(details)
            ))

        existing_key = conn.execute("""
            SELECT * FROM refunds
            WHERE idempotency_key = %s
        """, (request.idempotency_key,)).fetchone()

        if existing_key:
            if existing_key["order_id"] != request.order_id:
                return result(
                    "rejected",
                    "Idempotency key belongs to another order."
                )

            return result(
                "duplicate",
                "Original refund returned. No additional refund issued.",
                refund_id=existing_key["refund_id"],
                amount_paise=existing_key["amount_paise"]
            )

        existing_order = conn.execute("""
            SELECT * FROM refunds WHERE order_id = %s
        """, (request.order_id,)).fetchone()

        if existing_order:
            return result(
                "duplicate",
                "This order has already been refunded.",
                refund_id=existing_order["refund_id"],
                amount_paise=existing_order["amount_paise"]
            )

        # Recheck eligibility at execution time.
        eligibility_started = time.perf_counter()

        eligibility = eligibility_engine(
            EligibilityInput(order_id=request.order_id),
            db_path=db_path,
            conn=conn
        )

        record_timing(
            "eligibility_revalidation",
            eligibility_started
        )

        if not eligibility.eligible:
            return result("rejected", eligibility.reason)

        if (
            request.expected_amount_paise
            != eligibility.refund_amount_paise
        ):
            return result(
                "rejected",
                "Refund amount changed. New approval required."
            )

        # Savepoint allows partial work to be undone.
        conn.execute("SAVEPOINT refund_operation")

        if eligibility.requires_cancellation:
            conn.execute("""
                UPDATE shipments
                SET status = 'cancelled'
                WHERE order_id = %s
            """, (request.order_id,))

            trace.append("Shipment cancellation completed.")

        for attempt in range(1, MAX_ATTEMPTS + 1):

            attempt_started = time.perf_counter()

            try:
                trace.append(f"Refund attempt {attempt}")

                if chaos_mode:
                    if (
                        request.order_id == CHAOS_503_ORDER
                        and attempt == 1
                    ):
                        raise TemporaryServiceError(
                            "503 Service Unavailable"
                        )

                    if request.order_id == CHAOS_TIMEOUT_ORDER:
                        raise TimeoutError(
                            "Refund service timed out"
                        )

                refund_id = f"REF-{uuid4().hex[:12]}"

                conn.execute("""
                    INSERT INTO refunds (
                        refund_id,
                        order_id,
                        amount_paise,
                        idempotency_key,
                        created_at
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    refund_id,
                    request.order_id,
                    eligibility.refund_amount_paise,
                    request.idempotency_key,
                    datetime.now(timezone.utc).isoformat()
                ))

                conn.execute("""
                    UPDATE orders
                    SET status = 'refunded'
                    WHERE order_id = %s
                """, (request.order_id,))

                conn.execute(
                    "RELEASE SAVEPOINT refund_operation"
                )

                trace.append("Refund committed successfully.")

                audit("refund_success", {
                    "refund_id": refund_id,
                    "amount_paise": eligibility.refund_amount_paise,
                    "trace": trace
                })
                record_timing(
                    "refund_attempt_success",
                    attempt_started,
                    attempt
                )
                return result(
                    "success",
                    "Refund completed successfully.",
                    refund_id=refund_id,
                    amount_paise=eligibility.refund_amount_paise
                )

            except (TemporaryServiceError, TimeoutError) as exc:
                record_timing(
                    "refund_attempt_failed",
                    attempt_started,
                    attempt
                )


                trace.append(str(exc))

                if attempt < MAX_ATTEMPTS:
                    retries += 1

                    delay = 0.2 * (2 ** (attempt - 1))

                    trace.append(
                        f"Retrying after {delay:.1f} seconds"
                    )

                    backoff_started = time.perf_counter()

                    time.sleep(delay)

                    record_timing(
                        "retry_backoff",
                        backoff_started,
                        attempt
                    )
                    
        # All attempts failed: undo partial database changes.
        compensation_started = time.perf_counter()

        conn.execute(
            "ROLLBACK TO SAVEPOINT refund_operation"
        )

        conn.execute(
            "RELEASE SAVEPOINT refund_operation"
        )

        record_timing(
            "shipment_compensation",
            compensation_started
        )

        trace.append("Partial changes rolled back.")
        trace.append("Escalated for manual review.")

        audit("refund_compensated", {
            "trace": trace
        })

        return result(
            "compensated",
            "Refund failed after limited retries. "
            "Previous shipment state restored. "
            "No refund issued. Manual review required."
        )
