# VentureTwin Core Financial and Simulation Model Card — alpha 0.1.0

## Purpose

This program provides an **illustrative, conditional** startup model for order-based small businesses. It helps explore costs, pricing, constraints, market shocks, and interventions. It does NOT estimate empirically calibrated startup survival odds or validate genuine customer demand.

## Supported business archetype

One: an order-based business with daily modeled demand, one selling price, one variable cost per fulfilled order, monthly fixed cost, monthly marketing expense, operating days and max units from equipment, staff and stock.

## Demand assumptions

```
price_factor = (price / reference_price)^(-price_elasticity)
marketing_factor = [1 + marketing_strength*log1p(marketing/scale)] /
                   [1 + marketing_strength*log1p(reference_marketing/scale)]
expected_orders_t = daily_orders * operating_days * price_factor * marketing_factor
                  * competitor_multiplier * (1 - shock.demand_drop)
                  * (1 - shock.competitor_pressure) * (1 + monthly_growth)^(t-1)
fulfilled = min(max(0, expected_orders), equipment_capacity, staff_capacity, stock_limit)
```

Shock factors take effect within `start_month..start_month+duration_months-1`. Marketing may change simultaneously. Price and marketing responses are assumed elasticities, not observed causal effects.

## Money and working capital

```
revenue_t = price * fulfilled_orders_t
profit_t = revenue_t - variable_unit_cost_t*fulfilled_orders_t - fixed_cost_t - marketing_t
cash_at_launch = available_capital - setup_cost
cash_t = cash_{t-1} + profit_t
```

Simplifying assumptions: cash paid and received in the same period, no deferred receivables/payables, inventory acquisition treated as per-order variable cost without separate initial inventory cash, no taxes, debt, depreciation, financing facilities, multiple currencies, or interest. **Do not present this as full accounting financial statements.** The Ultimate financial model will be more detailed.

Operating break-even: `(fixed_cost + marketing) / (price - variable_cost)` when unit contribution positive, otherwise infeasible. Check equipment, staff and stock capacity for feasibility. Payback occurs when cumulative post-launch operating profit exceeds setup expense; it is neither discounted payback nor accounting return on investment.

## Monte Carlo uncertainty

- Default: 10,000 independent seeded paths over 12 months.
- Shared macro normal shock raises input costs and reduces demand across months; separate normal idiosyncratic terms per path and month.
- Lognormal multipliers are centered approximately around 1.
- The user's demand and cost volatility define the modeled distribution. No empirical calibration is applied to the synthetic fixture.
- Quantile series (P10/P50/P90) and **model-conditional** shortfall frequencies are returned. These are not a forecast confidence certificate.
- Paired comparisons reuse identical random normal variates to reduce sampling noise.

## Adversarial search

Enumerates a bounded shock grid with normalized sum-of-fractions constraint (the total shock budget). Selects the candidate with smallest minimum cash; ties use terminal cash. This is a grid search, **not a proof of global optimality** over all continuous shock possibilities. Shock ranges are hypothetical and should be justified with actual data where possible.

## Rescue candidates

Pre-launch finite candidates: price changes, marketing changes, plausible modeled expense/supply reductions, equipment expansion. One-time investment costs are represented as additional setup cash outflow. Rescue options do not currently model procurement or contractual lead times or empirical ability to negotiate a discount. If no modeled candidate satisfies the defined minimum cash target, the system returns `no_feasible_rescue_within_actions_and_budget`.

## Evidence and provenance

Pilot CSV requires `date,orders,open_day,source_type` and forbids duplicate dates or negative orders. A Gamma-Poisson model updates a daily-order-rate assumption from a prior with explicit exposure-days. This update presumes comparable days and no major stockout censoring; it is not calibrated conversion or proof of population demand. Source types are **self-reported**. Old case runs are saved independently in SQLite.

## Proof verification

JSON includes full case, shock, model version, seed, run count and computed summaries. Canonical SHA-256 detects receipt alterations, and verification recomputes outputs under the same engine version. This does NOT authenticate external evidence, detect malicious source provenance, or establish physical startup outcomes.

## Known limitations / evaluation

- No real market outcome backtesting or external validity testing.
- No multi-market competitor behavioral calibration; pressure is an assumed demand-response multiplier.
- No recurring supply lead times, inventory conservation through months, staff scheduling or cost financing schedules.
- No fairness or bias audit of synthetic customer hypotheses.
- No public-cloud production security assessment, multi-tenant isolation, rate-limiting or broad accessibility audit.
- The open-source map adapter is disabled by default and must honor data licenses and service usage terms.
- The complete Ultimate roadmap is in `plan.md` and is NOT implemented.
