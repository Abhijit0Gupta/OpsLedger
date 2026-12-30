
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )


class OrderLookupInput(StrictModel):
    order_id: str = Field(pattern=r"^ORD-\d{4}$")


class OrderDetails(StrictModel):
    order_id: str
    account_id: str
    product: str
    amount_paise: int
    order_date: str
    delivery_date: str | None
    status: str
    shipment_status: str
    tier: Literal["standard", "premium", "enterprise"]
    region: str
    defective: bool
    fraud_flag: bool
    return_condition_ok: bool
    already_refunded: bool
    suspicious_notes: bool


class EligibilityInput(OrderLookupInput):
    pass


class EligibilityResult(StrictModel):
    order_id: str
    eligible: bool
    reason: str
    original_amount_paise: int
    refund_amount_paise: int = 0
    fee_paise: int = 0
    refund_window_days: int = 0
    days_since_delivery: int | None = None
    requires_cancellation: bool = False
    escalation_required: bool = False
    citations: list[str] = Field(default_factory=list)


class RefundInput(OrderLookupInput):
    idempotency_key: str = Field(min_length=16)
    approved: bool
    expected_amount_paise: int = Field(gt=0)


class ExecutionTiming(StrictModel):
    step: str
    duration_ms: float
    attempt: int | None = None

class RefundResult(StrictModel):
    order_id: str
    status: Literal[
        "success",
        "duplicate",
        "rejected",
        "compensated",
        "escalated"
    ]
    message: str
    refund_id: str | None = None
    amount_paise: int = 0
    retries: int = 0
    trace: list[str] = Field(default_factory=list)
    timings: list[ExecutionTiming] = Field(default_factory=list)
