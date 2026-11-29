"""Audit-friendly Markdown report; all numbers are recomputed from the Python model."""
from __future__ import annotations
from .models import BusinessCase, Shock, MODEL_VERSION
from .engine import monthly_forecast
from .simulation import simulate
from .insights import scenarios, risks, pricing
from .decisions import priorities
from .market_evidence import MarketReview, review_market
from .working_capital import WorkingCapitalPlan, project_working_capital
from .proof import digest


def render_report(case:BusinessCase,shock:Shock,seed:int,runs:int,market:MarketReview|None=None,operations:WorkingCapitalPlan|None=None,observations:list[dict]|None=None)->str:
    def cell(value):
        return str(value).replace('|', r'\|').replace('\r', ' ').replace('\n', ' ')
    f=monthly_forecast(case,shock)
    s=simulate(case,shock,seed=seed,runs=runs)
    sc=scenarios(case)['scenarios']
    risk=risks(case,shock)['risks']
    price=pricing(case)
    evidence=priorities(case)['priorities']
    summary=f['summary']
    payback_text=(f'month {summary["payback_month"]}' if summary['payback_month'] is not None else f'not reached within {case.months} months')
    lines=[
        '# VentureTwin — Startup Viability & Decision Audit',
        '',f'**Business:** {case.name}',f'**Area:** {case.location}',
        f'**Engine:** {MODEL_VERSION} · **Scenario seed:** {seed} · **Monte Carlo runs:** {runs}',
        f'**Case digest (SHA-256):** `{digest(case.model_dump(mode="json"))}`',
        '',
        '> All financial outcomes and risk frequencies are conditional on explicit model inputs. They are not calibrated probabilities of real startup success, proof of actual demand or financial advice.',
        '',
        '## 1. Model inputs and limitations',
        f'- Input evidence classification: **{case.source_type}**.',
        f'- Investment capital: ₹{case.capital:,.2f}; setup expense: ₹{case.setup_cost:,.2f}.',
        f'- Assumed daily orders: {case.daily_orders:,.2f}; active days/month: {case.operating_days}.',
        f'- Price: ₹{case.price:,.2f}; variable cost: ₹{case.variable_cost:,.2f}; fixed expense: ₹{case.fixed_cost:,.2f}; marketing: ₹{case.marketing:,.2f}.',
        '- Base model assumes sales and cost cash settlement in the same month; tax, depreciation and loan repayment are excluded.',
        '- Demand elasticity, marketing response and competitor pressure are assumptions and may not apply in real markets.',
        '',
        '## 2. Financial forecast',
        f'- Starting cash after setup: **₹{f["after_setup_cash"]:,.2f}**.',
        f'- First-month operating profit: **₹{f["monthly"][0]["operating_profit"]:,.2f}**.',
        f'- Closing cash after {case.months} months: **₹{summary["closing_cash"]:,.2f}**.',
        f'- First modeled cash shortage: **{summary["first_cash_shortfall_month"] if summary["first_cash_shortfall_month"] is not None else "none within forecast"}**.',
        f'- Minimum cash: **₹{summary["minimum_cash"]:,.2f}**; liquidity gap: ₹{summary["capital_gap"]:,.2f}.',
        f'- Setup-spend payback: **{payback_text}** (simplified cumulative operating profit vs setup expenditure; not a total investor return).',
        f'- Monthly break-even units: **{summary["break_even_monthly_orders"]}**; whole daily units: **{summary["break_even_daily_whole_orders"]}**; within capacity: **{summary["break_even_feasible"]}**.',
        '',
        '| Month | Demand | Fulfilled | Revenue (₹) | Operating profit (₹) | Closing cash (₹) |',
        '|---:|---:|---:|---:|---:|---:|',
    ]
    for row in f['monthly']:
        lines.append(f'| {row["month"]} | {row["demand"]:,.1f} | {row["orders"]:,.1f} | {row["revenue"]:,.0f} | {row["operating_profit"]:,.0f} | {row["closing_cash"]:,.0f} |')
    costs=f['cost_breakdown']
    lines.extend([
        '',
        '## 2A. Month-one cost reconciliation',
        f'- Starting capital: ₹{costs["starting_capital"]:,.2f}. Setup and equipment spending: ₹{costs["setup_and_equipment_spending"]:,.2f}.',
        f'- Cash after initial setup: ₹{costs["cash_after_startup"]:,.2f}.',
        f'- Fixed monthly operating expenses: ₹{costs["fixed_monthly_expenses"]:,.2f}.',
        f'- Marketing expenditure: ₹{costs["baseline_monthly_marketing"]:,.2f}.',
        f'- Monthly unit procurement: ₹{costs["baseline_monthly_unit_procurement"]:,.2f}.',
        f'- Total month-one operating expenses: ₹{costs["baseline_monthly_expenses"]:,.2f}.',
        f'- Month-one operating profit: ₹{costs["baseline_monthly_operating_profit"]:,.2f}.',
        '- Monthly procurement is charged once in the simplified same-month model; upfront opening inventory is not separately modeled.',
    ])
    if case.assumption_sources:
        lines.extend(['', '### Sources for current model inputs',
                      'Source labels are supplied by the user or import process; external authenticity is not verified.',
                      '| Assumption | Value | Basis | Source | Digest |',
                      '|:--|--:|:--|:--|:--|'])
        for field, source in sorted(case.assumption_sources.items()):
            lines.append(f'| {cell(field)} | {source.value} | {source.basis} | {cell(source.source_title)} | {source.source_digest_sha256 or "none"} |')
    if case.customer_segments:
        lines.extend(['', '### Customer funnel inputs behind daily demand',
                      'These segment records are founder supplied and are not independent evidence of reach or conversion.',
                      '| Segment | Channel | Reach/month | Conversion | Orders/buyer/month | Basis | Source note |',
                      '|:--|:--|--:|--:|--:|:--|:--|'])
        for seg in case.customer_segments:
            lines.append(f'| {cell(seg.name)} | {cell(seg.channel)} | {seg.reachable_people_per_month} | {seg.purchase_conversion} | {seg.orders_per_customer_per_month} | {seg.basis} | {cell(seg.source_note)} |')
    lines.extend(['','## 3. Scenarios and modeled uncertainty','','### Named assumption scenarios','',
        '| Scenario | Closing cash (₹) | Minimum cash (₹) |', '|:--|--:|--:|'])
    for item in sc:
        x=item['summary'];lines.append(f'| {item["label"]} | {x["closing_cash"]:,.0f} | {x["minimum_cash"]:,.0f} |')
    cc=s['summary']['closing_cash']
    lines.extend(['','### Monte Carlo output',
        f'- Closing cash P10/P50/P90: **₹{cc["p10"]:,.0f} / ₹{cc["p50"]:,.0f} / ₹{cc["p90"]:,.0f}**.',
        f'- Fraction of modeled paths with a cash shortfall: **{s["summary"]["cash_shortfall_frequency"]:.1%}**.',
        '- Percentiles are model-conditional, not estimates calibrated against measured startup outcomes.',
        '',
        '## 4. Pricing alternatives',
        f'Assumed price elasticity: **{case.price_elasticity}**. Real willingness to pay must be tested.',
        '', '| Tested price (₹) | Month-one profit (₹) | Modeled demand orders |','|--:|--:|--:|'])
    for opt in price['options']:
        lines.append(f'| {opt["price"]:,.2f} | {opt["operating_profit_month_1"]:,.0f} | {opt["demand_orders_month_1"]:,.1f} |')
    lines.extend(['','## 5. Risks and operational constraints'])
    for r in risk:
        lines.append(f'- **{r["severity"].upper()} — {r["label"]}:** {r["trigger"]}. Suggested check: {r["mitigation"]}')
    lines.extend(['',f'- Capacity ceiling: {summary["maximum_monthly_capacity"]:,.1f} orders/month, bound by **{summary["monthly_bottleneck"]}**.',
                  '', '## 6. Evidence priorities / next validation steps'])
    for p in evidence[:4]:
        lines.append(f'- **{p["label"]}** — {p["experiment"]}; heuristic priority {p["priority_heuristic"]}; illustrative experiment budget ₹{p["estimated_experiment_budget"]:,.0f}.')
    lines.extend(['', '### Validation observations for this exact case',
                  'User-entered records only; no source authentication or representativeness check. These entries do not automatically change model inputs.'])
    if observations:
        lines.extend(['', '| Assumption | Metric | Value | Unit | Sample | Period | Method | Provenance | Status |',
                      '|:--|:--|--:|:--|--:|:--|:--|:--|:--|'])
        for record in observations:
            period=(f'{record.get("start_date") or "unspecified"} to {record.get("end_date") or "unspecified"}')
            provenance=f'{record["source_type"]}; {record.get("source_note") or "no source note"}'
            lines.append(f'| {cell(record["assumption"])} | {cell(record["metric"])} | {cell(record["observed_value"])} | {cell(record["unit"])} | {cell(record["sample_size"])} | {cell(period)} | {cell(record["method"])} | {cell(provenance)} | {cell(record["verification_status"])} |')
    else:
        lines.append('No validation observations recorded for this case in this session.')
    if market:
        review=review_market(market)
        lines.extend(['','## 7. Founder-supplied market evidence',f'Ledger SHA-256: `{review["ledger_sha256"]}`',
            f'Evidence entries: **{review["evidence_count"]}**. Sourced competitor records: **{review["competitor_count"]}**.',
            f'Unverified financial assumptions: {", ".join(review["unverified_assumptions"]) or "none in this submitted ledger"}.',
            '- **Source authenticity has not been independently verified by this software.**'])
        for c in review['competitors']:
            lines.append(f'- **{c["name"]}** ({c["category"]}): {c["source_url"]}; observation {c["observed_on"]}; published price {c["public_price"] if c["public_price"] is not None else "unknown"}. Presence does not establish market share.')
        if review['conflicts']:
            lines.append(f'- Evidence conflicts: {", ".join(x["assumption"] for x in review["conflicts"])}.')
    if operations:
        op=project_working_capital(operations)
        lines.extend(['','## 8. Separate inventory and cash-timing model',
            '- **Not integrated into the Monte Carlo paths or risk probabilities above.**',
            f'- Closing cash after inventory purchases, collections and financing: ₹{op["summary"]["closing_cash"]:,.2f}.',
            f'- Uncollected revenue: ₹{op["summary"]["uncollected_revenue"]:,.2f}. Unpaid stock purchases: ₹{op["summary"]["unpaid_inventory_purchases"]:,.2f}.',
            f'- Lost/unfulfilled orders: {op["summary"]["total_lost_orders"]:,.2f}.'])
        plan_data=operations.model_dump(mode='json')
        lines.extend(['',f'**Operational plan digest (SHA-256):** `{digest(plan_data)}`',
            'This digest identifies the supplied plan; it does not authenticate the inputs.',
            '', '| Operational assumption | Value |', '|---|---:|'])
        for key,value in plan_data.items():
            if key not in {'case','shock'}:
                lines.append(f'| {key} | {cell(value)} |')
        lines.extend(['', 'Operational shock assumptions:', '| Shock | Value |', '|---|---:|'])
        for key,value in plan_data['shock'].items():
            lines.append(f'| {key} | {cell(value)} |')
        lines.extend(['', '### Operational monthly cash evidence',
            '| Month | Revenue booked | Cash collected | Stock purchases paid | Operating profit | Closing cash |',
            '|---:|---:|---:|---:|---:|---:|'])
        for row in op['monthly']:
            lines.append(f'| {row["month"]} | {row["revenue_booked"]:,.2f} | {row["customer_cash_collected"]:,.2f} | {row["inventory_purchases_paid"]:,.2f} | {row["operating_profit"]:,.2f} | {row["closing_cash"]:,.2f} |')
        lines.extend(['']+[f'- {caveat}' for caveat in op['caveats']])
    lines.extend(['','## 9. Attribution and interpretation',
        '- Deterministic equations, Monte Carlo simulator, and operational model: VentureTwin implementation.',
        '- Market and competitor records: founder-supplied, linked individually above when provided.',
        '- No independent empirical forecast-accuracy claims are made in this report.',
        '- Before investing: verify demand with customers, confirm supplier/rent quotes, test price assumptions and inspect cash-timing constraints.',
        '', f'**Model proof hash:** `{digest({"case":case.model_dump(mode="json"),"shock":shock.model_dump(mode="json"),"seed":seed,"runs":runs,"model_version":MODEL_VERSION})}`',
        ''])
    return '\n'.join(lines)
