"""Versioned API domain schemas. Currency: INR, prices in rupees for MVP."""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field, model_validator, ConfigDict

MODEL_VERSION = "core-0.1.0"

class CustomerSegment(BaseModel):
    model_config = ConfigDict(extra="forbid")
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


class AssumptionSource(BaseModel):
    """Source of one current numeric input, not a claim of source authenticity."""
    model_config = ConfigDict(extra="forbid")
    basis: Literal["synthetic", "founder_estimate", "reported_observation", "published_statistic"]
    value: float = Field(allow_inf_nan=False)
    source_title: str = Field(min_length=3, max_length=200)
    source_digest_sha256: str = Field(default="", pattern=r"^$|^[0-9a-f]{64}$")
    method: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def require_report_reference(self):
        if self.basis in {"reported_observation", "published_statistic"} and not self.source_digest_sha256:
            raise ValueError("Reported or published input needs a source digest")
        return self

class BusinessCase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(default="Coffee Kiosk (Synthetic Demo)", min_length=2, max_length=100)
    description: str = Field(default="Order-based small business; all values illustrative.", max_length=1000)
    archetype: Literal["order_based"] = "order_based"
    location: str = Field(default="Chennai, India (hypothetical)", max_length=180)
    currency: Literal["INR"] = "INR"
    capital: float = Field(default=400000, ge=0, le=1e11)
    setup_cost: float = Field(default=250000, ge=0, le=1e11)
    daily_orders: float = Field(default=60, ge=0, le=1e7)
    operating_days: int = Field(default=26, ge=0, le=31)
    price: float = Field(default=120, gt=0, le=1e8)
    reference_price: float = Field(default=120, gt=0, le=1e8)
    variable_cost: float = Field(default=50, ge=0, le=1e8)
    fixed_cost: float = Field(default=80000, ge=0, le=1e10)
    marketing: float = Field(default=15000, ge=0, le=1e10)
    reference_marketing: float = Field(default=15000, ge=0, le=1e10)
    marketing_reference_scale: float = Field(default=15000, gt=0, le=1e10)
    marketing_strength: float = Field(default=0.35, ge=0, le=3)
    price_elasticity: float = Field(default=0.8, ge=0, le=6)
    capacity_per_day: float = Field(default=100, ge=0, le=1e7)
    staff_capacity_per_day: float = Field(default=100, ge=0, le=1e7)
    stock_limit_per_month: float = Field(default=100000, ge=0, le=1e9)
    competitor_multiplier: float = Field(default=1, ge=0, le=2)
    monthly_growth: float = Field(default=0, ge=-0.5, le=0.5)
    demand_volatility: float = Field(default=0.18, ge=0, le=1.5)
    cost_volatility: float = Field(default=0.08, ge=0, le=1.5)
    months: int = Field(default=12, ge=1, le=60)
    source_type: Literal["synthetic", "founder_estimate", "observed"] = "synthetic"
    customer_segments: list[CustomerSegment] = Field(default_factory=list, max_length=8, description="Founder-supplied segment inputs used for the current demand estimate; not externally verified")
    assumption_sources: dict[str, AssumptionSource] = Field(default_factory=dict, max_length=30, description="Per-input source labels for current numeric assumptions; references are not independently authenticated")

    @model_validator(mode="after")
    def checked(self):
        if self.setup_cost > self.capital * 100 and self.capital > 0:
            raise ValueError("setup cost is implausibly greater than available capital; review values")
        allowed = {"capital", "setup_cost", "daily_orders", "operating_days", "price",
                   "reference_price", "variable_cost", "fixed_cost", "marketing",
                   "reference_marketing", "marketing_reference_scale", "marketing_strength",
                   "price_elasticity", "capacity_per_day", "staff_capacity_per_day",
                   "stock_limit_per_month", "competitor_multiplier", "monthly_growth",
                   "demand_volatility", "cost_volatility", "months"}
        for key, source in self.assumption_sources.items():
            if key not in allowed:
                raise ValueError(f"Unsupported assumption source field: {key}")
            if abs(float(getattr(self, key)) - source.value) > max(1e-9, abs(source.value) * 1e-9):
                raise ValueError(f"Source value for {key} does not match the current case input")
        return self

class Shock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    demand_drop: float = Field(default=0, ge=0, le=0.95)
    competitor_pressure: float = Field(default=0, ge=0, le=0.95)
    supply_increase: float = Field(default=0, ge=0, le=3)
    marketing_change: float = Field(default=0, ge=-1, le=5)
    start_month: int = Field(default=1, ge=1, le=60)
    duration_months: int = Field(default=60, ge=1, le=60)

class ForecastRequest(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)

class SimulationRequest(ForecastRequest):
    seed: int = Field(default=42, ge=0, le=2**32-1)
    runs: int = Field(default=10000, ge=100, le=50000)
    parent_run_id: str | None = Field(default=None, pattern=r'^[0-9a-f-]{36}$')

    @model_validator(mode="after")
    def bounded_work(self):
        if self.runs * self.case.months > 1_000_000:
            raise ValueError("Simulation workload limit: at most 1,000,000 path-months per request")
        return self

class AttackRequest(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    max_demand_drop: float = Field(default=0.4, ge=0, le=0.95)
    max_competitor_pressure: float = Field(default=0.3, ge=0, le=0.95)
    max_supply_increase: float = Field(default=0.3, ge=0, le=3)
    shock_budget: float = Field(default=1.5, ge=0, le=3)
    grid_steps: int = Field(default=7, ge=2, le=16)

class RescueRequest(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)
    seed: int = Field(default=42, ge=0, le=2**32-1)
    runs: int = Field(default=1000, ge=100, le=20000)
    max_upfront_spend: float = Field(default=25000, ge=0, le=1e9)
    minimum_cash_target: float = Field(default=0, ge=-1e9, le=1e10)

    @model_validator(mode="after")
    def bounded_work(self):
        # Rescue performs repeated paired comparisons across candidates.
        if self.runs * self.case.months > 400_000:
            raise ValueError("Rescue workload limit: at most 400,000 path-months per request")
        return self

class ReverseRequest(BaseModel):
    case: BusinessCase = Field(default_factory=BusinessCase)
    shock: Shock = Field(default_factory=Shock)
    target_cash: float = Field(default=0, ge=-1e10, le=1e11)
    by_month: int = Field(default=12, ge=1, le=60)
    solve_for: Literal['daily_orders', 'operating_break_even', 'capital', 'fixed_cost', 'price'] = 'daily_orders'

class EvidencePreviewRequest(BaseModel):
    case: BusinessCase
    csv_text: str = Field(min_length=10, max_length=500000)
    prior_exposure_days: float = Field(default=5, gt=0, le=1000)

class EvidenceApplyRequest(EvidencePreviewRequest):
    accept_update: bool = False

class ProofRequest(SimulationRequest):
    pass

class ProofVerifyRequest(BaseModel):
    certificate: dict
