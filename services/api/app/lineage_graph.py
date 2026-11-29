"""Explainable, versioned baseline financial dependency graph.

The nodes are real backend calculations and case fields, NOT empirical causal
inference. One metric is traced at a time to keep the API/UI comprehensible.
"""
from __future__ import annotations

import math

from .engine import demand_factor, monthly_forecast
from .models import BusinessCase, MODEL_VERSION

# Each operation lists exactly which input or earlier operation influences it.
# Financial numeric values are always read from the production forecast kernel.
OPERATIONS = {
    "price_response": (
        "Demand response to price", "(price / reference_price) ** -price_elasticity",
        ("price", "reference_price", "price_elasticity"), "ratio",
    ),
    "marketing_response": (
        "Demand response to marketing", "marketing response at spend / marketing response at reference spend",
        ("marketing", "reference_marketing", "marketing_reference_scale", "marketing_strength"), "ratio",
    ),
    "demand_base": (
        "Month 1 requested orders", "daily_orders * operating_days * competitor_multiplier * price_response * marketing_response",
        ("daily_orders", "operating_days", "competitor_multiplier", "price_response", "marketing_response"), "orders",
    ),
    "capacity_limit": (
        "Maximum fulfilled orders / month", "min(equipment_per_day * days, staff_per_day * days, stock_limit)",
        ("capacity_per_day", "staff_capacity_per_day", "operating_days", "stock_limit_per_month"), "orders",
    ),
    "fulfilled_orders": (
        "Month 1 fulfilled orders", "min(month_1_requested_orders, monthly_capacity)",
        ("demand_base", "capacity_limit"), "orders",
    ),
    "revenue": (
        "Month 1 revenue", "fulfilled_orders * selling_price",
        ("fulfilled_orders", "price"), "INR",
    ),
    "variable_expense": (
        "Month 1 supply expense", "fulfilled_orders * variable_cost",
        ("fulfilled_orders", "variable_cost"), "INR",
    ),
    "operating_profit": (
        "Month 1 operating profit", "revenue - supply_expense - fixed_cost - marketing",
        ("revenue", "variable_expense", "fixed_cost", "marketing"), "INR",
    ),
    "total_operating_profit": (
        "Cumulative operating profit", "sum over months of [min(monthly_demand, capacity) * (price - unit_cost) - fixed_cost - marketing]",
        ("demand_base", "capacity_limit", "monthly_growth", "months",
         "price", "variable_cost", "fixed_cost", "marketing"), "INR",
    ),
    "initial_cash": (
        "Cash available after setup", "starting_capital - setup_cost",
        ("capital", "setup_cost"), "INR",
    ),
    "closing_cash": (
        "Closing cash at forecast horizon", "initial_cash + sum(monthly_operating_profit)",
        ("initial_cash", "total_operating_profit"), "INR",
    ),
    "unit_contribution": (
        "Contribution per order", "selling_price - variable_cost",
        ("price", "variable_cost"), "INR/order",
    ),
    "break_even_monthly": (
        "Required monthly orders", "(fixed_cost + marketing) / contribution, if contribution > 0",
        ("fixed_cost", "marketing", "unit_contribution"), "orders",
    ),
    "break_even": (
        "Required whole daily orders", "ceil(required_monthly_orders / operating_days), constrained by monthly capacity",
        ("break_even_monthly", "operating_days", "capacity_limit"), "orders/day",
    ),
}
TARGETS = ("revenue", "operating_profit", "closing_cash", "break_even")


def build_lineage(case: BusinessCase, metric: str) -> dict:
    if metric not in TARGETS:
        raise ValueError("Supported metrics: " + ", ".join(TARGETS))

    forecast = monthly_forecast(case)
    month_one = forecast["monthly"][0]
    summary = forecast["summary"]
    price_factor = (case.price / case.reference_price) ** (-case.price_elasticity)
    marketing_factor = demand_factor(case, case.price, case.marketing) / price_factor

    # These are *displayed values from the existing engine*, not a second financial
    # implementation. Prevents a lineage panel from disagreeing with the forecast.
    values = {
        "price_response": round(price_factor, 8),
        "marketing_response": round(marketing_factor, 8),
        "demand_base": month_one["demand"],
        "capacity_limit": summary["maximum_monthly_capacity"],
        "fulfilled_orders": month_one["orders"],
        "revenue": month_one["revenue"],
        "variable_expense": month_one["variable_costs"],
        "operating_profit": month_one["operating_profit"],
        "total_operating_profit": summary["total_operating_profit"],
        "initial_cash": forecast["after_setup_cash"],
        "closing_cash": summary["closing_cash"],
        "unit_contribution": round(case.price - case.variable_cost, 2),
        "break_even_monthly": summary["break_even_monthly_orders"],
        "break_even": summary["break_even_daily_whole_orders"],
    }

    visited: set[str] = set()
    operation_order: list[str] = []
    input_keys: set[str] = set()

    def visit(name: str):
        if name in OPERATIONS:
            if name in visited:
                return
            visited.add(name)
            for prerequisite in OPERATIONS[name][2]:
                visit(prerequisite)
            operation_order.append(name)
        else:
            if name not in type(case).model_fields:
                raise ValueError("Graph references unknown input: " + name)
            input_keys.add(name)

    visit(metric)

    def source_row(field: str) -> dict:
        source = case.assumption_sources.get(field)
        return {
            "field": field,
            "value": getattr(case, field),
            "source_type": source.basis if source else case.source_type,
            "source_title": source.source_title if source else "No per-variable source recorded",
            "source_digest_sha256": source.source_digest_sha256 if source else "",
            "method": source.method if source else "",
            "verified_external_source": False,
        }

    inputs = [
        source_row(field) for field in type(case).model_fields
        if field in input_keys
    ]
    stage_nodes = [
        {
            "id": name,
            "type": "calculation",
            "label": OPERATIONS[name][0],
            "formula": OPERATIONS[name][1],
            "depends_on": list(OPERATIONS[name][2]),
            "value": values[name],
            "unit": OPERATIONS[name][3],
        }
        for name in operation_order
    ]
    input_nodes = [
        {
            "id": row["field"],
            "type": "assumption",
            "label": row["field"].replace("_", " ").title(),
            "value": row["value"],
            "source_type": row["source_type"],
            "source_title": row["source_title"],
            "source_digest_sha256": row["source_digest_sha256"],
            "verified_external_source": False,
        }
        for row in inputs
    ]
    edges = [
        {"from": prerequisite, "to": stage["id"]}
        for stage in stage_nodes
        for prerequisite in stage["depends_on"]
    ]

    return {
        "model_version": MODEL_VERSION,
        "metric": metric,
        "formula": OPERATIONS[metric][1],
        "inputs": inputs,  # backwards-compatible with current source audit UI/tests
        "graph": {
            "graph_version": "assumption-dna-0.2.0",
            "output_node": metric,
            "output_value": values[metric],
            "output_unit": OPERATIONS[metric][3],
            "break_even_feasible": summary["break_even_feasible"] if metric == "break_even" else None,
            "nodes": input_nodes + stage_nodes,
            "edges": edges,
            "stages": stage_nodes,
        },
        "note": (
            "Directed formula dependency graph for the baseline simplified finance model. "
            "Sources are founder-provided labels, not authenticated measurements. "
            "Month 1 revenue/profit and end-of-horizon closing cash are separate targets. "
            "Shocks, deferred cash settlement, taxes and financing schedules are not represented "
            "by this baseline graph. These dependencies are computational, not independently "
            "established real-world causal relationships."
        ),
    }
