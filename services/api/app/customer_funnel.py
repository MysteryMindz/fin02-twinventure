"""Bottom-up order hypotheses. Inputs are founder supplied, not market facts."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from .models import BusinessCase, MODEL_VERSION


class CustomerSegment(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    channel: str = Field(min_length=2, max_length=100)
    reachable_people_per_month: int = Field(ge=0, le=10_000_000)
    purchase_conversion: float = Field(ge=0, le=1)
    orders_per_customer_per_month: float = Field(ge=0, le=100)
    basis: Literal["synthetic", "founder_estimate", "reported_observation"] = "founder_estimate"
    source_note: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def require_observation_reference(self):
        if self.basis == "reported_observation" and not self.source_note.strip():
            raise ValueError("Reported observations need a source and observation period")
        return self


class FunnelRequest(BaseModel):
    case: BusinessCase
    segments: list[CustomerSegment] = Field(min_length=1, max_length=8)


def calculate_funnel(request: FunnelRequest) -> dict:
    rows = []
    for segment in request.segments:
        buyers = segment.reachable_people_per_month * segment.purchase_conversion
        monthly_orders = buyers * segment.orders_per_customer_per_month
        rows.append({**segment.model_dump(), "modeled_buyers_per_month": round(buyers, 2),
                     "modeled_orders_per_month": round(monthly_orders, 2)})
    total = sum(row["modeled_orders_per_month"] for row in rows)
    daily = total / request.case.operating_days if request.case.operating_days else None
    warnings = ["Segments must describe distinct people; overlapping reach double-counts demand.",
                "Reach, conversion and purchase frequency are assumptions unless separately verified."]
    if request.case.operating_days == 0:
        warnings.append("Daily orders cannot be calculated with zero operating days.")
    if any(row["basis"] == "reported_observation" for row in rows):
        warnings.append("Reported observations are founder supplied; this calculator does not verify their source or representativeness.")
    if daily is not None and daily > min(request.case.capacity_per_day, request.case.staff_capacity_per_day):
        warnings.append("Modeled demand exceeds daily capacity; the financial engine will cap fulfilled orders.")
    return {"model_version": MODEL_VERSION, "segments": rows,
            "modeled_orders_per_month": round(total, 2),
            "suggested_daily_orders": round(daily, 4) if daily is not None else None,
            "current_daily_orders": request.case.daily_orders,
            "difference_from_current_daily_orders": round(daily - request.case.daily_orders, 4) if daily is not None else None,
            "status": "assumption_based_hypothesis", "warnings": warnings,
            "note": "This is a bottom-up conditional estimate, not measured market demand. Applying it requires an explicit user action."}
