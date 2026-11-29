"""Practical, explicitly provisional plans for testing model assumptions."""
from __future__ import annotations

from .decisions import priorities
from .engine import monthly_forecast
from .models import BusinessCase, MODEL_VERSION


def missions(case: BusinessCase, experiment_costs=None, *, honor_source_records: bool = True) -> dict:
    ranked = priorities(case, experiment_costs, honor_source_records=honor_source_records)["priorities"][:4]
    break_even = monthly_forecast(case)["summary"]["break_even_daily_whole_orders"]
    plans = {
        "daily_orders": ("Record paid orders and open hours on at least 14 operating days, including weekdays and weekends.",
                         "14 operating days minimum; extend if day-to-day variation is high", "dated order counts, open hours, channel, and any stockouts"),
        "price_elasticity": ("Offer two clearly recorded prices to comparable customer groups; track exposure and purchases for each.",
                             "Set a sample target after measuring baseline conversion and the smallest useful difference", "price, eligible exposures, purchases, dates, and allocation method"),
        "variable_cost": ("Request itemized quotations from independent suppliers for the same unit specification.",
                          "3 comparable quotations minimum", "dated unit prices, minimum order, taxes, freight, and validity"),
        "fixed_cost": ("Collect written rent, utility and staffing estimates for the intended location.",
                       "2 independent estimates per major uncertain cost", "dated written quotes, contract terms, and included charges"),
        "competitor_multiplier": ("Audit actual alternatives available to the same customers at the same time.",
                                  "5 relevant alternatives, or all if fewer exist", "source URL or visit date, location, price, and comparable offer"),
        "marketing_strength": ("Run a small randomized channel test and record spend through paid orders.",
                               "Set a sample target after measuring baseline conversion and the smallest useful difference", "channel, spend, exposures, purchases, dates, and allocation method"),
    }
    out = []
    for item in ranked:
        field = item["assumption"]
        method, target, evidence = plans[field]
        threshold = (
            f"Compare observed mean paid orders per open day with modeled break-even of {break_even}; "
            "also rerun the model using the observed estimate and its uncertainty."
            if field == "daily_orders" and break_even is not None else
            "Collect the stated evidence, then rerun the model across the measured range; "
            "check whether cash-shortfall classification changes."
        )
        out.append({
            "critical_assumption": field,
            "model_assumption_to_update": field,
            "execution_status": "proposed_not_executed",
            "external_verification": False,
            "source_basis": item['source_basis'],
            "hypothesis": f"Verify {item['label'].lower()} for this startup",
            "experiment": item["experiment"],
            "method": method,
            "sample_target": target,
            "evidence_to_record": evidence,
            "proposed_budget": item["estimated_experiment_budget"],
            "measurement": "Record observed values, dates, source and selection method; separate observations from estimates.",
            "decision_threshold": threshold,
        })
    return {"model_version": MODEL_VERSION, "missions": out, "status": "proposed_not_executed",
            "limitations": "Targets are planning minimums, not statistical power calculations or representative demand evidence. Budgets are illustrative."}
