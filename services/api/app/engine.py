"""Deterministic, explainable monthly finance + operational constraints.

No AI calculations. Baseline exactly matches reference price/marketing; shocks apply
only in their stated month window. Core assumes same-month cash settlement.
"""
from __future__ import annotations
import math
from dataclasses import replace
from .models import BusinessCase, Shock, MODEL_VERSION


def demand_factor(c: BusinessCase, price: float, marketing: float) -> float:
    price_response = (price / c.reference_price) ** (-c.price_elasticity)
    scale = c.marketing_reference_scale
    f = lambda m: 1 + c.marketing_strength * math.log1p(m / scale)
    return price_response * f(marketing) / f(c.reference_marketing)


def month_parameters(c: BusinessCase, shock: Shock, month: int) -> tuple[float, float, float, float]:
    active = shock.start_month <= month < shock.start_month + shock.duration_months
    m = c.marketing * (1 + shock.marketing_change) if active else c.marketing
    d = (1 - shock.demand_drop) * (1 - shock.competitor_pressure) if active else 1.0
    v = c.variable_cost * (1 + shock.supply_increase) if active else c.variable_cost
    return m, d, v, (1 if active else 0)


def monthly_forecast(c: BusinessCase, shock: Shock | None = None) -> dict:
    shock = shock or Shock()
    after_setup = c.capital - c.setup_cost
    cash = after_setup
    rows = []
    max_capacity = min(c.capacity_per_day * c.operating_days, c.staff_capacity_per_day * c.operating_days, c.stock_limit_per_month)
    shortfall_month = 0 if after_setup < 0 else None
    cumulative = 0.0
    payback = None
    for month in range(1, c.months + 1):
        marketing, demand_shock, variable_cost, active = month_parameters(c, shock, month)
        expected_orders = max(0, c.daily_orders * c.operating_days * demand_factor(c, c.price, marketing) * c.competitor_multiplier * demand_shock * ((1 + c.monthly_growth) ** (month - 1)))
        fulfilled = min(expected_orders, max_capacity)
        unmet = max(0.0, expected_orders - fulfilled)
        revenue = c.price * fulfilled
        variable_total = variable_cost * fulfilled
        profit = revenue - variable_total - c.fixed_cost - marketing
        cash += profit
        cumulative += profit
        if payback is None and cumulative >= c.setup_cost:
            payback = month
        if shortfall_month is None and cash < 0:
            shortfall_month = month
        rows.append({"month": month, "demand": round(expected_orders, 3), "orders": round(fulfilled, 3), "unmet_orders": round(unmet, 3), "revenue": round(revenue, 2), "variable_costs": round(variable_total, 2), "fixed_costs": c.fixed_cost, "marketing": round(marketing, 2), "operating_profit": round(profit, 2), "closing_cash": round(cash, 2), "shock_active": bool(active)})
    margin = c.price - c.variable_cost
    monthly_break_even_orders = (c.fixed_cost + c.marketing) / margin if margin > 0 else None
    daily_be = math.ceil(monthly_break_even_orders / c.operating_days) if monthly_break_even_orders is not None and c.operating_days else None
    feasible = monthly_break_even_orders is not None and monthly_break_even_orders <= max_capacity and c.operating_days > 0
    # This baseline does not model separately purchased opening stock; its
    # unit procurement is expensed when fulfilled. Detailed inventory cash
    # timing is available only in the versioned working-capital sidecar.
    first = rows[0]
    costs = {
        "starting_capital": round(c.capital, 2),
        "setup_and_equipment_spending": round(c.setup_cost, 2),
        "opening_inventory_spending": 0,
        "cash_after_startup": round(after_setup, 2),
        "fixed_monthly_expenses": round(first["fixed_costs"], 2),
        "baseline_monthly_marketing": first["marketing"],
        "baseline_monthly_unit_procurement": first["variable_costs"],
        "baseline_monthly_expenses": round(first["variable_costs"] + first["fixed_costs"] + first["marketing"], 2),
        "baseline_monthly_operating_profit": first["operating_profit"],
        "operational_monthly_capacity": round(max_capacity, 3),
        "scope": "Month-one costs under selected shock; simplified same-month procurement/settlement, no separate inventory purchase or financing",
    }
    return {"model_version": MODEL_VERSION, "cost_breakdown": costs, "assumptions": "Synthetic/founder estimates are not empirically calibrated predictions; same-month cash settlement; taxes/interest omitted.", "after_setup_cash": round(after_setup, 2), "monthly": rows, "summary": {"total_revenue": round(sum(x['revenue'] for x in rows), 2), "total_operating_profit": round(sum(x['operating_profit'] for x in rows), 2), "closing_cash": round(cash, 2), "first_cash_shortfall_month": shortfall_month, "payback_month": payback, "break_even_monthly_orders": round(monthly_break_even_orders, 3) if monthly_break_even_orders is not None else None, "break_even_daily_whole_orders": daily_be, "break_even_feasible": feasible, "maximum_monthly_capacity": round(max_capacity, 3), "monthly_bottleneck": "stock" if max_capacity == c.stock_limit_per_month else "staff" if max_capacity == c.staff_capacity_per_day * c.operating_days else "equipment", "minimum_cash": round(min([after_setup]+[r['closing_cash'] for r in rows]), 2), "capital_gap": round(max(0, -min([after_setup]+[r['closing_cash'] for r in rows])),2)}}
