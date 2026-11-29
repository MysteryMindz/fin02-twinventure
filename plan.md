# VentureTwin — FINAL Core-First Build Master Plan (`plan.md`)

> **Implementation rule:** FINISH, VERIFY, FREEZE AND DEMO **PLAN 1 — CORE** before implementing **PLAN 2 — ULTIMATE**. Plan 2 extends the same repository, domain contracts, financial engine, evidence ledger and simulation API. Never trade a stable Core for partially completed Ultimate features.
>
> **For agentic builders:** Execute checkboxes in dependency order, use tests-first development, commit each completed work package, and retain a releasable `core-stable` tag. Do not claim a feature works from its mockup. A release gate passes only after automated tests and the actual end-to-end user interaction succeed.

**Problem:** Clash of Commits — **PS-FIN-02: Build an AI-Powered Startup Validation & Market Simulation Engine**  
**Product:** **VentureTwin — Startup Decision War Room**  
**Primary pitch:** **"Break the startup. Trace the failure. Simulate the rescue. Validate before investing."**  
**Version:** Final specification · 29 November 2026 (IST)  
**Status:** Product specification / implementation plan. **Neither deck nor this document represents implemented, measured or empirically validated product performance. Core and Ultimate are implementation targets until code and tests are supplied.**


## Final scope lock: implement, measure, and prove — do not add more feature names

The project has **two separate final releases on the SAME codebase**, not two competing prototypes. **Core is the first complete product** and must satisfy the supplied PS-FIN-02 directly. Ultimate is an additive extension and can never be required to complete a Core workflow. The feature inventory below is **frozen**: C01–C29 and U3.1–U3.15 are mandatory specification targets, but each capability can share infrastructure or screens. Do not inflate feature count by splitting one calculation into decorative widgets.

**Core must pass these six judge-proof challenges before a team member says it is complete:**

| Judge action, without presenter guidance | Required observable result | Evidence to archive |
| --- | --- | --- |
| Enter a new valid order-based startup case | Target customers, sourced competitor context when available, setup/opex, editable demand/pricing estimates, monthly revenue/profit/break-even/payback | Input JSON, source/assumption ledger, screenshot, numeric fixture |
| Change ALL six PS inputs | Demand, selling price, marketing, supply costs, competitor activity, capital change the correct downstream financial/risk results; best/realistic/worst appear | Six distinct test IDs, before/after outputs, no stale charts |
| Force capacity/stock constraints and a market shock | Orders fulfilled cannot exceed constraints; revenue/profit/cash reflect the actual loss; 10k seeded simulations rerun | Constraints test, random seed, scenario/output snapshots |
| Run Break My Startup, Autopsy and Rescue | Adversarial attack respects bounds; formula-linked failure chain; at least two costed interventions compared under paired shocks; infeasible rescue reported honestly | Optimizer constraints, deterministic replay, feasibility proof/report |
| Import a small customer/pilot observation CSV | New immutable evidence snapshot, input validation, uncertainty update and materially recomputed conditional forecast; earlier run unchanged | Fixture + validation errors + model snapshots + before/after report |
| Export and independently replay proof | Case hash, model version, seed, sourced assumptions, solver settings, scenarios, limitations and matching numbers on replay | Decision proof certificate + verification result |

**Ultimate must not erase Core evidence.** Implement additive modules only after the full Core test matrix is green and both offline and live demos succeed. Do not claim novelty merely because the platform uses LLMs, Monte Carlo, multi-agents or financial dashboards; comparable features exist elsewhere. Our defensible claim is an unusually integrated, auditable *research → model → attack → repair → validate → learn* workflow.

**Release truth labels:** `PROPOSED`, `IMPLEMENTED`, `INDEPENDENTLY_TESTED`, `DEMO_VERIFIED`. Every PPT claim and README feature badge must be generated from the same feature-status register. If a feature lacks an end-to-end test, leave it marked proposed. The illustrative coffee-kiosk example is **synthetic**, including any demonstration customer records, and is never presented as an observed Indian market benchmark.

**Performance measurement after code exists:** collect simulation latency median/p95 and memory at specified run counts; independent arithmetic correctness across all fixtures; replay identity; solver feasibility/constraint violation count; source traceability; and task-based evaluator comprehension. Report the actual numbers, including failures. Never prefill a claimed 95% startup-prediction accuracy.

## Executive decision

One product, two releasable stages:

- **Plan 1 — CORE, mandatory first:** A complete, judge-controllable decision laboratory for **order-based small businesses** (coffee kiosk, cloud kitchen, small retail, service counter). Includes idea extraction, customer and competitor hypotheses, source-labeled assumptions, pilot-data import and evidence priority, defensible cost and demand models, monthly financial forecast, capacity/stock/staff constraints, Monte Carlo simulation, **Break My Startup** adversarial search, **Failure Autopsy** dependency explanation, **Reverse Solve**, **Startup Rescue Lab** tested interventions, **Assumption DNA**, **Validation Missions**, comparison dashboard, Judge Challenge Mode, reproducible Decision Proof Certificates, independent benchmarks and exportable report. It must be self-contained, reproducible and able to run in offline demo mode.
- **Plan 2 — ULTIMATE, only after Core is frozen:** Generalize via validated industry archetypes; real customer-experiment ingestion; richer financial statements and working capital; calibrated forecasting; agent-based customer/competitor/supplier models; full operations and logistics twin; robust multi-objective optimization; expected value-of-information; actual-vs-forecast learning; collaboration, security and production hardening. This remains a **model-assisted decision system**, never a promise to know the real future.

**Why this differs from an AI business plan:** Research and numerical assumptions flow into a deterministic/stochastic business model; the user or bounded adversarial search attacks that model; the app traces the shock to specific formula-driven failures; a constrained solver evaluates feasible interventions under **the same shocks**; it then proposes experiments to resolve the most decision-sensitive unknowns. This connected, demonstrable loop is the product's signature—not a claim that its constituent techniques were invented here.

## Last-mile competitive features retained in Core

The final Core retains the existing real-time **Break → Diagnose → Rescue → Reverse Solve → Validate** product and adds five independently testable Core differentiators, all mandatory before tagging Core stable:

1. **Real Evidence Import (C25):** user-provided pilot/transaction observations update the modeled demand assumption through an explicit, auditable estimator; preserve original run. Synthetic demonstration rows are marked synthetic and cannot be described as genuine pilot results.
2. **Decision Proof Certificate (C26):** portable JSON + human-readable report: assumption/evidence hashes, equation version, seed, attack search bounds, optimizer objective/constraints, baseline and modified outcomes, tests, and uncertainty notes. This is a reproducibility/audit receipt, **not a formal proof of accuracy or a guarantee of a business outcome**.
3. **Judge Challenge Mode (C27):** unscripted live inputs, stress budgets, custom targets, user-provided evidence and a reproducible challenge log. Handles infeasible cases without fake success messages.
4. **Benchmark & Evaluation Harness (C28):** fixed financial fixtures, seeded sensitivity cases, naive spreadsheet and slider-only baselines, a controlled LLM-only comparator where permitted; captures arithmetic errors, explanation fidelity, elapsed time and source traceability. Never invent improvement percentages.
5. **Evidence Priority Engine (C29):** ranks which unknown would be most likely to change a decision, using uncertainty, parameter sensitivity, decision-boundary proximity and experiment cost. Core is a transparent **heuristic**, not rigorous expected value of information.

**Final differentiation thesis:** An independent reviewer can change the startup's evidence and strategy constraints live, break the model, verify the failure chain, compare feasible rescue actions, ask what evidence would most change the decision, and obtain a re-runnable proof receipt. The claim is the integrated and testable founder experience—not that any single algorithm is unprecedented.

**Core freeze checkpoint:** all C01–C29 must work with a shared `StartupCase` and pass the test/demo gates. Plan 2 is a strictly additive extension and cannot be a prerequisite for the Core PPT, API, report or offline demo.

## Competition and artifact constraints

- Organizer upload page: <https://clash-of-commits.ieeerasvitc.in/submit> — official template, PPT/PDF upload, max 20 MB, PS-FIN-02 selection, team form for 3–5.
- Public event: <https://clash-of-commits.devfolio.co/overview> — online idea deck, top 120 shortlisted, Dec 4–5 2026 offline 24-hour build, technical depth/impact/innovation/execution, top 8 finals.
- **Slide-count discrepancy resolved for this delivery:** The official supplied PowerPoint template contains **eight slides**, while public Devfolio text mentions **ten slides**. Per the user’s explicit instruction, **both companion decks follow the exact original eight-slide organizer template**, preserving its structure and artwork. Detailed specifications, competitive evidence and demo timings are included in speaker notes and this `plan.md`. Confirm the event rules before submission.
- Main submission: **Core deck**, because it is self-contained and describes a coherent demonstrable release. Ultimate deck is the aspirational extension, clearly marked **planned**.
- Do not assume existing project code can be submitted as new hackathon work without checking originality/build-window rules. Keep commit history and attribute all third-party assets, data and models. Do not invent team names, e-mails, interviews or test results.

## Competitive reality and differentiation

**Documented overlap:** LivePlan offers scenario forecasts and actuals tracking; Upmetrics offers AI plans and financial forecasts, pricing changes, what-if analysis and actuals; Idea Simulator advertises Monte Carlo/system dynamics/agent-based simulation. Cite actual product sources; do **not** assert that competitors lack features unless independently verified. [Sources](#sources-and-licenses).

**Our proposed advantage:** a single reproducible loop with a **bounded adversarial shock finder**, formula-linked **failure autopsy**, **paired costed rescue search**, **reverse feasibility solver**, and a **decision-sensitive evidence mission**—all tied to an editable provenance graph. The novelty argument is about the combined founder workflow, its clear implementation and user value, *not* the originality of Monte Carlo or AI chat.

### Three non-negotiable principles

1. **Evidence != assumption != output.** Every important number has provenance, units, geography, time and uncertainty. An LLM output is not independent market evidence.
2. **Simulation != empirical probability of real startup failure.** All stochastic frequencies are conditional on the distributions and causal/structural assumptions chosen. Confidence is earned through calibration and validation—not by running more random samples.
3. **Intervention != magic rescue.** Every action has cost, lead time, constraints, possible demand side effects and failure to improve as a valid outcome.

---

# PLAN 1 — CORE: COMPLETE HACKATHON RELEASE

## 1.1 Goal and strict scope

**A founder can:** enter an order-based business idea; verify/edit customer, market and cost assumptions; inspect local competitors where sourced data exists; build a financially consistent 12–18 month base case; run 10,000 seeded scenarios; instruct the system to find a bounded failure scenario; inspect the loss chain; request feasible rescue options; reverse-solve for demand/price/funding targets; and receive a customer-validation mission and a reproducible report.

**Supported in Core:** one rigorously implemented order-based archetype with optional subtemplates for coffee kiosk, cloud kitchen and small retail; single location; one currency per case; monthly cash accounting; a configurable daily-order model and capacity/stock/staff constraints. This is enough to meaningfully demonstrate the PS. It is **not** a generic SaaS, manufacturing or marketplace financial predictor.

**Explicit Core exclusions:** empirically calibrated startup success scores; complete tax, payroll and interest accounting; automatic accurate footfall; scraping restricted sites; full agent-based synthetic market; automatic real-world banking actions; autonomous investor recommendations; omniscient competitor behavior. Those remain labeled limits or Ultimate upgrades.

## 1.1A Mandatory PS-FIN-02 acceptance matrix — BEFORE any differentiator

> **Hard rule:** The adversarial attack/rescue experience is **ADDITIVE**, not a substitute for the stated problem. The first screen and first demo minute must establish startup validation and market/financial evaluation. All items below are Core P0 and must be covered in the Main Submission deck. Their original inputs must be exposed to a judge, calculations must come from actual code, and sources/assumptions must be shown.

| Exact PS-FIN-02 requirement | Core implementation | Required live demonstration / test | Plan 2 extension |
|---|---|---|---|
| Evaluate a business idea with AI | C01 typed AI extraction plus C02 founder interview & archetype validity | Enter a business idea and see an editable model; unsupported types warned | Multi-business idea portfolio and specialized industry agents |
| Analyze target customers | C03 segment personas as *hypotheses*, channels, discovery prompts | Show target segment, size/demand premise and evidence status | Actual survey/interview/preorder experiments, validated cohorts |
| Estimate market demand | C03 bottom-up order demand with price/marketing response plus C25 pilot updates | Change estimated daily orders; compare baseline vs new pilot dataset; do not imply unsupported true demand | Empirically calibrated demand forecasts; uncertainty/backtesting |
| Estimate startup costs | C06 initial setup, equipment/deposits/stock/startup cash | Change capex and see capital after startup / cash runway move | Full capex, depreciation, financing and tax handling |
| Estimate operational costs | C06 fixed, variable, workforce, marketing, supplier costs | Show cost breakdown and monthly expense effect | Working-capital, payroll, inventory purchasing, creditors |
| Identify competitors | C04 geospatial licensed POI/category lookups and manual rival hypotheses | Show sourced rivals with data coverage warnings; no invented competitor revenue | Competitor strategies, reactive simulations, multi-location benchmarking |
| Calculate pricing strategies | C07 contribution and elasticity / break-even comparison | Price slider changes quantity, revenue, margin and capacity effects, not price alone | Calibrated elasticity, price discrimination, customer segments |
| Forecast revenue | C08 month-by-month orders × price, sales constrained by staff/stock/capacity | Revenue table and chart agree with backend | Multi-stream cohort revenue and full accounting |
| Evaluate profitability | C08 gross contribution, operating profit, cash movement | Verify synthetic fixture: +₹14,200/month baseline and −₹13,100/month after shock | Three-statement profitability, debt/tax/working capital |
| Calculate break-even timelines | C08 operating unit break-even, cash-shortfall month and investment payback horizon | 53 daily orders break-even in synthetic fixture; payback correctly 'not reached' when needed | Financial/investor-specific IRR and cash-return metrics |
| Modify customer demand | C11/C20 demand controls and uncertainty ranges | Judge adjusts daily orders / demand shock and reruns | Updated pilot/history-dependent demand |
| Modify pricing | C07/C11/C20 price slider and price response | Judge updates unit price; effect flows through revenue and demand | Robust optimized dynamic pricing |
| Modify marketing expenditure | C06/C11/C20 monthly M, response coefficient and spending | Judge raises/lower marketing; cost counted exactly once | Channel attribution and causal marketing tests |
| Modify supply costs | C06/C11/C20 unit procurement cost, event shocks | Judge increases supply cost; per-unit margin and profit change | Supplier network delays, inventory procurement simulation |
| Modify competitor activity | C04/C11/C20 discount/entry pressure, duration and onset | Judge creates competitor-entry scenario; assumptions clearly disclosed | Agent-based competing firms with tested behavioral rules |
| Modify available capital | C06/C11/C20 initial cash, financing if represented | Judge reduces capital; shortfall month and funding gap change | Funding, debt, equity and financial covenant scenarios |
| Simulate multiple possible business scenarios | C10/C11 10k seeded Monte Carlo paths, scenario presets, transparent distributions | Show optimistic/base/downside *scenarios* and P10/P50/P90 *quantiles* separately | Correlated complex shocks and multiple model families |
| Identify failure risks | C12/C13/C17 failure thresholds, bounded attack, formula-linked autopsy | Show exact cash-shortfall cause and breach month | Expanded strategic, legal, tech and operational risks |
| Detect resource bottlenecks | C09 staff, equipment, inventory capacity; C17 warnings | Increase demand beyond available stock and show lost/fulfillable orders | Full event-driven operations, queues, suppliers |
| Recommend strategic decisions | C15/C16 constrained, costed rescue comparisons and C18 validation mission | Test multiple strategies under shared random shocks, expose no-solution cases | Robust Pareto optimization, value of information |
| Interactive outcome dashboard | C20, charts, widgets, source view and C22 report | Every judge input updates numerical charts and report | Additional industry-specific reports and living model |
| Best, worst and realistic comparisons | C11 explicit assumptions for favorable/base/downside, with conditional stochastic quantiles | Compare scenario outcomes side by side and explain uncertainty | Calibrated stress scenario models |

**PS completeness test:** a reviewer using only the Core build must be able to run the sequence **idea → customer/market research → cost and pricing plan → demand/revenue/profit/break-even → all six parameter changes → optimistic/base/downside and Monte Carlo → risk and bottleneck findings → strategy recommendations → export**. Only then does the new **Break → Autopsy → Rescue → Validate → Learn** competitive layer count as finished. A dashboard screenshot without back-end computations fails.

**Primary demo principle:** show *business validation* first; use the adversarial attack/rescue as the standout *second act*, not the entire product. Allocate roughly the first 80–100 seconds to the complete PS baseline and the next 120–140 seconds to judge-controlled novel capabilities, plus evidence update/proof export as the closing act.

## 1.2 Complete Core feature inventory (all required for Core release)

| ID | Module / user-visible feature | Actual working behavior | Acceptance evidence |
| --- | --- | --- | --- |
| C01 | Idea-to-model parser | Typed AI draft: archetype, customer segments, channels, costs, unknowns | Missing information shown; manual fallback |
| C02 | Founder assumptions wizard | Guided capital, rent, price, expected orders, operating days, staff, supply | Correct units and validated numeric ranges |
| C03 | Customer Validation Lite | Target-customer hypotheses, channel, bottom-up funnel/demand estimate | Clear assumption vs observation labels |
| C04 | Market Battlefield | Geocoded locality when permitted, sourced competitor locations/categories, qualitative trends | Source/date and missing-data state; no invented competitors |
| C05 | Assumption DNA | Click any key metric to inspect inputs, formulas, source metadata and downstream dependencies | Trace output back to each driver |
| C06 | Cost Builder | Setup capex, inventory at launch, fixed+variable costs, marketing, staffing | Cost totals and margin checks match fixtures |
| C07 | Pricing Studio | Profit response to price, model-labeled elasticity, margin sensitivity | Baseline anchored; elasticity fully editable |
| C08 | Financial Twin Lite | Monthly orders, revenue, operating profit, simplified cash, runway, break-even/payback | Hand-checks + accounting consistency |
| C09 | Capacity & Operations Lite | Stock availability, staff throughput, service capacity, replenishment delay | Fulfilled orders never exceed constraints |
| C10 | Monte Carlo Engine | Seeded 10k paths, correlated/persistent shocks, P10/P50/P90 | Reproducible, valid distributions |
| C11 | Scenario Lab | Baseline, optimistic, downside; competitor entry, supply cost, demand, marketing, capital shocks | Scenarios are documented inputs, not fake predictions |
| C12 | Break My Startup | Bounded adversarial search finds a plausible damaging scenario or minimum shock to violate target | Constraints respected; adversarial objective reported |
| C13 | Failure Autopsy | Formula/graph pathway: shock → business mechanism → financial consequence | Every link is computed or clearly hypothetical |
| C14 | Reverse Solve | Solve e.g. minimum daily orders, maximum affordable rent, required funding | Solver checks residual and feasibility constraints |
| C15 | Startup Rescue Lab | Search price, costs, sourcing, hours, capacity, marketing, capital options with costs/limits | Same shocks, objective, action cost and no-solution support |
| C16 | Strategy Arena | Side-by-side baseline vs interventions, paired stochastic comparisons, Pareto/guardrails | Identical strategies yield zero paired delta |
| C17 | Risk Radar | Liquidity, margin, infeasible break-even, inventory/staff, evidence weakness, model sensitivity | Each risk tied to a trigger and mitigation |
| C18 | Validation Missions | Recommend real interview, preorder, pilot or pricing test for critical uncertain assumption | Predefined hypothesis, sample plan, metric and threshold |
| C19 | AI Copilot (tool-grounded) | Ask why risk changed; LLM calls typed simulator/lookup tools, cites returned outputs | No invented outputs or unsupported claims |
| C20 | Interactive War Room | Single judge-friendly workspace showing input → attack → autopsy → rescue → mission | Live controls produce actual backend state changes |
| C21 | Scenario Replay | Save versions, provenance, model version, RNG seed and previous strategies | Past result fully reproducible |
| C22 | Viability Report | Export assumptions, charts, financial results, comparison, constraints, sources and validation missions | Export numbers match persisted run |
| C23 | Offline Demo Fixture | Deterministic startup case, local market-evidence stub marked synthetic, all core engines runnable offline | Live demo works with AI/network disabled |
| C24 | Quality & Transparency | Numerical, statistical, API, privacy, UI and accessibility tests; explicit model limitations | Release checklist passes; errors nonfatal |
| C25 | Real Evidence Import | Upload CSV / enter pilot daily orders, dates and open days; validate schema, units, provenance and sampling bias; update demand assumptions without overwriting old runs | Two nonidentical evidence snapshots produce explicitly distinct modeled forecasts; synthetic mode visibly labeled |
| C26 | Decision Proof Certificate | Export signed-by-hash (not cryptographically authenticated) JSON + readable audit receipt recording model, assumptions, seeds, constraints, attack/rescue objectives and results | Replay verifies hashes and recomputed metrics; tampering is detected by digest mismatch |
| C27 | Judge Challenge Mode | Accept arbitrary *valid* budget/shock/target controls, optional pilot import and replayable unscripted tasks | Judge can alter at least 6 variables and run attack → autopsy → rescue → mission without presenter intervention |
| C28 | Benchmark & Evaluation Harness | Compare core engines against fixed baseline arithmetic, a deterministic spreadsheet-like model and slider-only stress tests; optional LLM-only challenge | All benchmark prompts/data, rules, version, sample sizes, timings and failures are reproducible; no fabricated advantage |
| C29 | Evidence Priority Engine | Identify high-leverage unverified assumptions likely to flip the modeled decision; propose measured experiments with costs and thresholds | Priority order changes appropriately when uncertainty, boundary proximity or experiment price changes |

**Release discipline:** These are *mandatory product abilities*, not necessarily 29 separate services. Several are views over the same model. Product quality is measured by coherent behavior, not feature count.

## 1.3 Core user journey and five main app surfaces

1. **Startup Studio:** enter idea, category, location, budget; parse draft; review missing questions and source-labeled assumptions.
2. **Market Battlefield / Assumption DNA:** inspect public competitor context, customer hypotheses, assumption evidence confidence and numerical lineage.
3. **Financial Twin:** edit price, q/day, fixed/variable costs, marketing, setup, stock, staff and capacity; see income, cash, margin, operating break-even and payback estimates.
4. **Startup War Room:** compare scenario bands; click **Break My Startup**; inspect adversarial shock budget, failure month and autopsy chain; use **Reverse Solve** and **Rescue Lab**; compare interventions.
5. **Decision & Validation:** create targeted validation missions; export source-aware decision report and saved run for replay.

**Core high-stakes loop:** On the War Room a judge can import pilot observations, re-run the exact case, challenge the viability target, inspect the evidence-priority ranking and export a decision proof certificate. The previously saved baseline remains immutable, enabling a before/after evidence comparison.

**UI core interaction:** all War Room buttons call real backend endpoints. Text must visibly distinguish *measured*, *user-estimated*, *derived*, *synthetic* and *unknown* fields. A missing API response shows an error/fallback instead of fabricated metrics.

## 1.4 Shared contracts to be stable for Ultimate

**Canonical entity types (persist immutable run snapshots):**

- `StartupCase`: `id, schema_version, archetype, location, currency, horizon_months, founder_goals, assumption_ids`.
- `Assumption`: `id, metric, value, unit, origin=[observed|external|founder_estimate|synthetic|derived|unknown], min/mode/max?, confidence_reason, source_refs, valid_as_of, geography, archetype, status`.
- `EvidenceRecord`: `id, title, publisher, url?, fetched_at, published_at?, coverage, rights, excerpt_hash, claim_ids, confidence_flags`.
- `DependencyEdge`: `upstream_metric, downstream_metric, operator_or_function_id, justification, model_version`.
- `FinancialResult`: `monthly_rows, unit_economics, break_even, payback?, liquidity_flags, assumptions_hash`.
- `ShockSpec`: `shock_id, affected_variables, bounds, onset, duration, correlation_group, scenario_label`.
- `SimulationSpec`: `model_version, seed, runs, horizon, distributions, shocks, fixed_constraints, risk_thresholds`.
- `SimulationResult`: `run_id, quantile_series, per-path_summary, cash_shortfall_frequency, failure_time_distribution, sensitivity, input_hash`.
- `AdversarialResult`: `objective, shock_budget, tested_candidates, worst_feasible_case, first_violation?, feasibility_certificate, assumption_warnings`.
- `StrategyCandidate`: `action_ids, costs, lead_times, constraints, affected_variables, source_basis, execution_flags`.
- `StrategyComparison`: `base_run_id, comparator_ids, paired_delta_distribution, risk_deltas, extra_capital, Pareto_flags, tradeoffs`.
- `ValidationMission`: `hypothesis, target_segment, experiment_type, sample_plan, metric, pass_fail_threshold, estimated_budget, evidence_gained`.
- `PilotObservation`: `observation_id, case_id, event_date, exposure_days, orders, segment?, channel?, source_type, genuinely_observed, currency?, consent_basis?, import_id`.
- `EvidenceUpdate`: `parent_case_id, new_case_id, imported_records, estimator_id, sample_warnings, before_after_assumptions, prior_version, timestamp`.
- `ChallengeSpec`: `challenge_id, case_snapshot_id, decision_target, allowed_knobs, shock_bounds, capital_limit, random_seed?, judge_notes?`.
- `ProofCertificate`: `proof_version, case_hash, input_hash, evidence_snapshot_hash, model_version, seed, objective, feasibility_constraints, scenario_ids, attack_result, rescue_comparison, run_id, digest_sha256, tests_summary, limitations, generated_at`.
- `BenchmarkRecord`: `case_id, method, pinned_version, testcase_count, arithmetic_error_count, provenance_coverage, elapsed_ms, acceptance_status`.
- `EvidencePriority`: `assumption_id, uncertainty_width, decision_flip_fraction, model_sensitivity, experiment_cost, ranking_method, limitations, proposed_mission_id`.

**Immutability:** incoming pilot evidence **creates a new case snapshot**, never silently edits historical forecast or a signed-by-hash receipt; both the raw sample and transformed estimate are retained. Hash digest assures internal consistency, not external authenticity or real-world truth.

**Type system rules:** currencies use minor units or Decimal for money where needed; durations explicit; ratios in `[0,1]` unless labeled percentage; all time series carry a month index and model version; client uses generated OpenAPI types, not duplicated hand-maintained interfaces.

## 1.5 Core technical architecture

```text
Next.js / TS / Tailwind / shadcn UI / Recharts-Plotly
  Startup Studio | Market Battlefield | Financial Twin | WAR ROOM | Reports
                | typed HTTPS JSON + versioned schema
FastAPI + Pydantic domain module (validated business rules)
  ├── Intake adapter (structured LLM; optional; editable proposals only)
  ├── Evidence + provenance DAG (public source adapters, status, license)
  ├── Financial kernel (deterministic; no LLM arithmetic)
  ├── Operations-lite constraints (staff / stock / throughput)
  ├── Stochastic sampler (NumPy/SciPy, bounded correlated events)
  ├── Adversarial search (feasible shock constraints)
  ├── Autopsy & reverse feasibility solver (formula/graph traversal)
  ├── Rescue optimizer + paired evaluator (candidate actions, costs, CRN)
  ├── Validation-mission rules (evidence needs and experiment plans)
  └── Report service (immutable run + reference/limitation ledger)
PostgreSQL: startup, assumptions, evidence, runs, interventions, missions
Offline: bundled synthetic `fixtures/coffee_kiosk.json` + cached fixture view
```

**Technology:** Next.js + TypeScript, FastAPI + Pydantic, NumPy/SciPy, PostgreSQL, Recharts/Plotly, MapLibre (optional map where legal data available), pytest and Playwright. Build a modular monolith; use separate background workers only for long-running jobs, not microservice complexity in Core.

**Proposed repository:**

```text
venturetwin/
  apps/web/app/{new,market,financials,war-room,decisions,reports}/
  apps/web/components/{AssumptionEditor,SourceChip,CashFanChart,ShockControls,
                         AutopsyGraph,StrategyArena,ReverseSolve,ValidationMission}/
  apps/web/lib/api-client.ts
  services/api/app/{main.py,schemas.py,domain/,finance/,operations/,simulation/,
                    adversarial/,optimization/,strategy/,evidence/,intelligence/,
                    decisions/,reports/,persistence/}
  services/api/tests/{unit,integration,property,contract}/
  packages/contracts/
  fixtures/{coffee_kiosk.json,offline_market_context.json}
  docs/{model-card.md,assumption-ledger.md,privacy.md,attribution.md,
        architecture.md,runbook.md,judge-demo.md}
  .github/workflows/ci.yml
  README.md
```

## 1.6 Deterministic mathematical model (Core)

**Month `t`, single order-based venture:**

```text
p0 = baseline sale price; p = trial price (positive)
q0 = baseline demand in daily orders at (p0, M0)
M0 = baseline marketing; M = test marketing; D = operating days in month
v_t = variable cost per fulfilled order; F_t = fixed monthly cost excluding M
Kstaff_t = staff-constrained orders/day; Kphysical_t = equipment capacity/day
Kstock_t = total monthly orders fulfillable with stocked inputs
C0 = initial capital; S = setup expense (all monetary flows correctly signed)

demand_price_factor = (p/p0)^(-elasticity)
marketing_factor = [1+k*log1p(M/ref)]/[1+k*log1p(M0/ref)]
expected_monthly_orders_t = max(0, q0*D*demand_price_factor*marketing_factor
                                * seasonality_t * macro_t * competitor_t)
fulfilled_orders_t = min(expected_monthly_orders_t,
                         Kstaff_t*D, Kphysical_t*D, Kstock_t)
revenue_t = p * fulfilled_orders_t
operating_profit_t = revenue_t - v_t*fulfilled_orders_t - F_t - M
cash_at_launch = C0-S-initial_inventory_cash-if_not_included_in_S
cash_t = cash_(t-1) + net_operating_cash_t - capex_t + financing_cash_t
```

**Accounting simplification:** in Core only, `net_operating_cash_t = operating_profit_t` *if* cash is received/paid in the same month, with taxes, interest, accruals and deferred working capital excluded and disclosed. Avoid double-counting initial inventory/setup. Core must not claim full three-statement forecasts.

- **Operating break-even:** `Q_BE = (F+M)/(p-v)` when `p>v`; round up for whole orders. Otherwise infeasible. Also infeasible if required sales exceed staff/equipment/stock limits.
- **Cash exhaustion:** earliest `t` with `cash_t < 0`. If no crossing, return `none within horizon`, never an invented month.
- **Capital gap:** amount required to keep minimum modeled cash at or above zero under chosen plan (excluding credit unless modeled).
- **Investment payback:** first month cumulative post-launch cash recovers the setup investment, with explicitly included cash-flow terms; label not reached when appropriate.
- **Price/marketing attribution:** ensure reference multipliers equal **1 at baseline** to avoid silently counting existing marketing twice.
- **Constraints:** spending and staffing cannot be negative, stock usage conserves units, fulfilled orders cannot exceed any capacity, action lead times prevent immediate effects where unrealistic.

### Checked SYNTHETIC demo fixture — never call it observed Chennai market data

| Input or output | Value |
| --- | --- |
| Opening capital / startup spend / cash after setup | ₹400,000 / ₹250,000 / ₹150,000 |
| Price / variable cost / operating days | ₹120 / ₹50 / 26 |
| Fixed + marketing / capacity | ₹95,000/month / 100 orders/day |
| Baseline demand | 60 orders/day => 1,560/month |
| Baseline revenue / variable cost | ₹187,200 / ₹78,000 |
| Baseline operating profit | **+₹14,200/month** |
| Break-even units | 95,000/(120-50)=1,357.14 => **53 whole orders/day** at 26 days |
| 25% demand shock | 45/day => 1,170/month |
| Shocked operating profit | 1,170×(120−50)−95,000 = **−₹13,100/month** |
| Cash after 12 unchanged shock months | 150,000−12×13,100 = **−₹7,200**, first below zero in **month 12** |
| One *illustrative* rescue trial | Reduce fixed spending by ₹15,000/month => shock operating profit **+₹1,900/month** (only if that saving is genuinely feasible) |

The last row illustrates what the engine would calculate, **not** a verified available real-world savings opportunity. Every financial fixture must be recomputed independently during QA.

## 1.7 Stochastic market simulator

- Run **10,000 seeded paths** over 12 months by default; expose more runs/horizon subject to performance limits. Vectorize calculations and record hardware-specific latency only when measured.
- Support distributions with explicit `{minimum,mode,maximum}` for founder-uncertain demand, supplier-cost volatility and competitor effects; include scenario-specific shared macro shocks and persistence for events that do not disappear after a month.
- Distinguish (a) **preset narratives** optimistic/base/downside from (b) **distribution percentiles** P10/P50/P90. Do not call P90 "best case" by default.
- Summaries: conditional first-cash-shortfall frequency, first crossing-month distribution, min cash, end cash, operating profit, break-even feasibility and funding-gap distribution.
- Separate uncertainty in unknown input parameters from purely random monthly variability; show what could be wrong with the distribution itself.
- Seed + frozen shock tensor must be recorded. To compare interventions, use **common random numbers** for the same external shocks; re-evaluate endogenous demand changes (e.g. price elasticity) under each action.
- If lack of empirical calibration prevents probability claims, show scenario-conditional frequency with clear bounds and caveats.

## 1.8 Break My Startup — bounded adversarial search

**User intent:** "Within a plausible range of disruptions, what makes my business fail most quickly or with the smallest shock?"

**Two modes, each run through the real financial/operations model:**

1. **Worst feasible stress:** Find shock vector `s` minimizing `min_t cash_t(s)` or end cash **subject to user-defined plausible shock bounds and a total shock budget**. Report adverse candidate, violated constraints and path.
2. **Minimum disruption to violate a target:** Minimize weighted distance `distance(s, neutral)` subject to `min_t cash_t(s)<0`, or `operating_profit_t<0`, using a documented optimization algorithm. If none exists inside the allowed region, return **no feasible failure found**.

Candidate shocks may include demand decline, supplier inflation, rent increase, competitor price/marketing entry, delayed replenishment and capacity loss. Enforce onset/duration, mutual exclusivity, sign and correlation constraints. Rank impact per unit stress budget; do not assume each shock equally plausible. Search is **an adversarial engineering test**, not an estimate of the likelihood of that combination.

**Test:** monotonic worsening under isolated demand/cost changes, exact constraint compliance, valid no-failure state, adversarial result reproducibility, solver termination, worst-case independently re-simulated.

## 1.9 Failure Autopsy — computational explanation

Maintain a versioned **dependency DAG**: price/demand/cost/supplier/staff => fulfilled sales => contribution => monthly operating cash => cash buffer => shortage. Display the actual graph path for a selected run. For each edge provide: formula or rule, inputs, resulting value, attribution to model assumptions, and provenance.

**Do not confuse causal explanation with causal proof.** A structural edge says how *our model* links variables; a true real-world causal effect requires separate evidence. Sensitivity or Shapley-style additive attribution (if used) is labeled as model attribution.

**Test:** when the user changes only supplier price, its dependency path and recalculated cash agree; a zero-impact independent variable does not appear as a driver; labels never cite missing evidence as verified.

## 1.10 Reverse Solve — threshold and feasibility search

Example queries: "Minimum sales/day for operating break-even?", "What maximum monthly rent keeps cash nonnegative for 12 months?", "What price would deliver 18-month payback under this demand response assumption?", "What funding buffer satisfies a cash shortfall rate below X under the assumed simulation?"

Use analytic solutions when exact (simple break-even) and bounded root search/constraint optimization otherwise. Return intervals when nonmonotonic elasticity or mixed decisions prevent a unique answer. Check capacity and demand elasticity; report **no feasible solution** rather than unbounded targets.

**Test:** solve then substitute the found parameter into original model; residual under tolerance and all constraints hold. Correct boundary behavior for zero contribution and insufficient capacity.

## 1.11 Startup Rescue Lab — constrained intervention search

**Candidate catalog:** lower variable cost through a quoted supplier, renegotiate rent, change staff hours, shift price, marketing spend, operating days, delivery fees, inventory policy, equipment capacity, staged financing. Each candidate defines cost, lead time, one-time cash spend, recurring spend/saving, feasibility bounds and side effects.

- **Objective examples:** maximize median ending cash with a strict capital budget; minimize conditional shortage rate; maximize downside P10 ending cash subject to a service-level constraint. Display chosen objective.
- Generate candidates via exhaustive sweeps/grid + SciPy constraints for small Core search spaces; limit combinations and report search coverage, avoiding false "globally optimal" claims.
- Re-run candidates against **identical sampled external shocks**; rank by relevant risk and financial outcomes; make action costs, required capital and trade-offs visible.
- Show **no feasible rescue** when all candidates violate constraints or fail target. Generate a **validation mission** to verify any unsubstantiated cost reduction / price elasticity before adoption.

**Test:** identically parameterized variants yield exactly zero paired delta; pure extra fixed cost never magically improves cash; intervention costs are subtracted; action lead time respected; infeasible options excluded; paired result matches independent forecast.

## 1.12 Assumption DNA, Market Battlefield and Validation Missions

**Assumption DNA**: evidence ledger, dependency edges and per-run impact ranking. Click a result such as `end_cash_P10` to see upstream variables, value, source type, units and uncertainty. Source quality axes: directness, age, representativeness, license, and contradictory evidence. No arbitrary "92% confidence" invented by an LLM.

**Market Battlefield**: licensed geospatial/business listing adapters. Optional OSM/Overpass POIs or another permitted provider; show location, category, timestamp, coverage gaps. Competitor presence is **context**, not automatic market share or sales prediction. If coverage is poor, the screen still works with user-entered competitor hypotheses. Do not scrape or store restricted third-party content.

**Validation Missions**: rank missing assumptions by (i) potential change in investment decision, (ii) current uncertainty and (iii) feasibility of measurement. Core can use **sensitivity × uncertainty × decision proximity** as a transparent heuristic; do not label it formal expected value of information. Generate a hypothesis, method (e.g., 100 targeted interviews, 2-week preorder test), measurement, predeclared threshold, cost cap and next action. Targets are *proposed experimental designs*, not sourced factual conversion rates.

## 1.12A Real Evidence Import: precise Core statistical rules

**Input contract:** CSV fields (`date, orders, open_day, source_type`) are required; optional `segment, channel, location, revenue, unit_price, consent_reference`. Use UTF-8, capped upload size, strict schema, calendar validation, duplicate detection, nonnegative integer counts, correct date ranges and one business/location per import unless explicitly grouped. Show bad rows, data range and selection limits before accepting. Never confuse `orders` with website visits or survey answers.

**Default estimator:** for observed daily order counts when exposure days are known and comparability is reasonable, use a transparent Gamma–Poisson update: prior rate `λ ~ Gamma(α0, β0)` (shape/rate); given total orders `N` across `D` valid operating days, posterior `λ | data ~ Gamma(α0+N, β0+D)`. Choose a documented weak/elicited prior; show sensitivity to the prior and do not force the posterior when days are nonrepresentative, stockouts censor demand, or counts have obvious overdispersion. Where conditions fail, show an empirical mean/range and ask for a better experiment instead of claiming a calibrated posterior. Founder can accept/reject suggested model update. This is an **assumption update**, not causal proof or representative market demand.

**Evaluation:** synthetic CSV fixture for deterministic testing; a separately labeled example of observed pilot data may only be used if genuinely collected with authorization. Updating 60/day to a different value must propagate through monthly financial results, Monte Carlo input ranges, failure trigger and recommended Validation Mission. The prior run stays replayable.

## 1.12B Decision Proof: explicit audit and reproducibility contract

Generate `certificate.json` + report appendix on every saved challenge. Record `StartupCase`, source evidence hashes, financial engine version, RNG seed, sampled distribution families, relevant ranges, perturbation budgets, adversarial objective, feasibility solver status, policy costs and delays, paired-comparison deltas, and any `no_feasible_rescue` result. Compute canonical SHA-256 over deterministic fields with a documented serialization policy. Export an independent `verify_certificate` routine that reloads the exact model and checks hashes and chosen numeric outputs within declared tolerances. This is **reproducible model evidence**, not proof that the physical business would succeed or that a public source is authentic.

## 1.12C Judge Challenge Mode — six independent challenge controls

One-screen controls: initial capital; demand assumptions; competitor shock magnitude/start; input-cost shock; staffing/inventory/capacity limit; and decision target (cash survival threshold or payback horizon). The judge can also upload a pilot sample and cap acceptable intervention spending. Every action updates a `ChallengeSession` event log; invalid cases return a meaningful error, and irreparable cases explicitly return no feasible rescue. Include `Reset to fixture`, `Surprise me (seeded constrained challenge)` and `Replay this exact run`, with measured latency surfaced separately from simulated business time.

## 1.12D Benchmark harness & evidence-priority objective

Benchmark fixture cases: baseline profitable; margin nonpositive; no customers; demand shock persists; price sensitivity changes sales; stockout; short staff shift; late supplier; zero operating days; insufficient capital; cheaper but delayed rescue; unconstrained impossible shock rejected; evidence import changes estimate; proof tamper detection; identical paired scenarios delta zero. For a spreadsheet-like comparator, use an independent minimal reference implementation; for slider-only compare whether it finds a failure under a fixed, documented search budget. LLM-only narrative comparison is optional and must use the same evidence/inputs and a scoring rubric; do not attribute capabilities to other commercial vendors without testing them directly.

Compute Core evidence priority with a documented heuristic such as `priority_i = flip_frequency_i × normalized_uncertainty_i × sensitivity_i / max(experiment_cost_i, epsilon)` with documented normalization and an actionable/no-action threshold. `flip_frequency_i` is the fraction of controlled sensitivity samples in which changing only assumption `i` changes the chosen modeled action or safety classification—not empirical frequency. Ensure very uncertain but irrelevant inputs rank below decision-critical ones, and reveal limitations when the model itself is structurally weak. Rigorous value of information belongs to Ultimate.

## 1.13 Core AI pipeline / security contract

LLM roles: draft the idea schema, extract named business entities, classify evidence, propose testable interventions, summarize **actual simulator JSON** and formulate validation missions. LLM must not own arithmetic or select market data as "verified" without source.

All outside content is untrusted. Parse into typed restricted fields; prevent tool command injection; retain source URLs and timestamps; validate numerical bounds server-side; limit query and payload sizes; prevent secret exposure; require user confirmation before any real-world action. If LLM provider is down, Core remains fully functional with manual form and deterministic help text.

## 1.14 Core API contracts

| Method / route | Real operation | Main input → output |
| --- | --- | --- |
| `POST /api/v1/ideas/interpret` | AI/manual draft | description → typed case draft + unknowns |
| `POST /api/v1/market/context` | source-aware market lookup | locality, category → evidence records / unavailable |
| `POST /api/v1/finance/forecast` | deterministic engine | StartupCase → monthly cash and break-even |
| `POST /api/v1/simulation/run` | Monte Carlo | StartupCase + SimulationSpec → SimulationResult |
| `POST /api/v1/attack/find` | adversarial search | case + attack bounds + objective → AdversarialResult |
| `POST /api/v1/autopsy/explain` | dependency tracing | run + selected metric/event → explanation DAG |
| `POST /api/v1/reverse/solve` | feasibility threshold solver | case + target + free variable/bounds → feasibility result |
| `POST /api/v1/rescue/search` | costed intervention optimizer | case + action constraints + objective → ranked candidates |
| `POST /api/v1/strategies/compare` | paired strategy tests | baseline + candidates + shocks → ComparisonResult |
| `POST /api/v1/validation/missions` | proposed real-world experiments | weak evidence + decision thresholds → mission specs |
| `GET /api/v1/runs/{id}` | immutable retrieval | run id → preserved inputs/model version/seed/results |
| `POST /api/v1/reports` | report generation | run ids → report file with evidence and limitations |
| `POST /api/v1/evidence/pilot-import` | validate observed/synthetic pilot records | CSV + case id → preview, warnings, proposed new assumption snapshot |
| `POST /api/v1/evidence/apply-update` | consented case update | reviewed import id → new immutable case version and estimator trace |
| `POST /api/v1/challenges` | judge-entered test | valid constraints + case + goal → challenge run ids, event log and guardrails |
| `POST /api/v1/evidence/priorities` | decision-relevant experiment ranking | case + uncertainty ranges + proposed costs → sorted priorities and mission links |
| `POST /api/v1/proofs` | compile model reproducibility receipt | run and comparisons → certificate JSON / readable appendix / SHA-256 digest |
| `POST /api/v1/proofs/verify` | verify saved receipt | exported receipt + matching model → replay / discrepancy report |
| `GET /api/v1/evaluation/benchmarks` | publish pinned test metrics | benchmark build version → counts, timings, failures, fixture basis |

Every route has an OpenAPI schema, bad-input behavior, saved `model_version`, and an integration test. Server does not accept arbitrary LLM-generated tool calls outside allowed names/args.

## 1.15 Core work packages — exact build order and verification

> **Implementation approach:** test-driven, small reversible commits, merge only after functional and integration tests pass. Every package has an owner but shares one schema. Assign ownership according to actual team skills; four suggested roles: A Finance/Simulation, B Market/AI/Evidence, C Frontend/Product, D Integration/QA/Release.

### P1.1 — Foundation, contracts and demo fixture

**Files** `services/api/app/schemas.py`, `services/api/app/main.py`, `packages/contracts/`, `fixtures/coffee_kiosk.json`, `services/api/tests/contract/`.

**Interfaces:** `validate_case(payload) -> StartupCase`; `GET /api/v1/fixtures/coffee-kiosk`.

- [ ] Create repo, backend/frontend skeleton, environment templates and pinned dependencies.
- [ ] Add invalid/boundary tests: empty business, nonpositive price, invalid month, empty source, wrong units, invalid date, negative cost with no credit interpretation.
- [ ] Implement typed schemas and seed fixture; expose health and fixture endpoint.
- [ ] Generate TypeScript client/schema; do not independently redefine fields in frontend.
- [ ] Build CI to run contract checks, core tests and frontend typecheck.
- [ ] Verify a fresh clone launches with local demo fixtures; commit.

### P1.2 — Financial kernel and accounting basis

**Files** `finance/forecast.py`, `finance/break_even.py`, `finance/cashflow.py`, `services/api/tests/unit/test_finance.py`.

**Interfaces:** `forecast(case: StartupCase, scenario: ScenarioSpec) -> FinancialResult`.

- [ ] Write tests for the fixed synthetic fixture: revenue ₹187,200, variable cost ₹78,000, operating profit +₹14,200, daily break-even 53.
- [ ] Write tests for 45/day shock: −₹13,100/month, first cash negative month 12 from ₹150,000 starting cash.
- [ ] Test impossible break-even when `p <= v` or sales capacity too low; zero operating days; negative cash; one-time capital; separate working-capital inputs; no payback within horizon.
- [ ] Implement kernel with Decimal money at public boundaries and deterministic numeric backend; document rounding and cash assumptions.
- [ ] Independently recompute with separate calculation / spreadsheet and assert agreement; commit.

### P1.3 — Staff, stock, supply and capacity (operations-lite)

**Files** `operations/capacity.py`, `operations/inventory.py`, `tests/unit/test_operations.py`.

- [ ] Add failing tests for staff throughput, equipment maximum, insufficient ingredients, delayed deliveries, replenishment costs and no negative inventory.
- [ ] Implement `fulfillment_limit(case, period, state) -> FulfillmentState` with stock conservation and lost-sales accounting.
- [ ] Verify financial sales equal **fulfilled**, not demanded, orders and intervention stock cost flows into cash.
- [ ] Commit.

### P1.4 — Seeded stochastic engine and sensitivity

**Files** `simulation/sampler.py`, `simulation/shocks.py`, `simulation/metrics.py`, `tests/property/test_simulation.py`.

**Interfaces:** `run_simulation(case: StartupCase, spec: SimulationSpec, shock_tensor?: Tensor) -> SimulationResult`.

- [ ] Failing tests: same seed repeatability; zero variance produces deterministic output; quantile ordering; frequencies within [0,1]; shortfall months 1..T; persistent competitor shock remains active; capacity respected.
- [ ] Implement 10k-path vectorized sampler, bounded variables, correlated scenario-level draws and monthly disturbances.
- [ ] Verify stochastic path cash balance against independent single-path deterministic forecast.
- [ ] Benchmark on demo hardware and record real latency; if slow, add async worker or limit paths without lying about performance.
- [ ] Commit.

### P1.5 — Market context, evidence ledger and founder interview

**Files** `market/providers.py`, `evidence/repository.py`, `intelligence/parser.py`, `tests/integration/test_evidence.py`.

- [ ] Define source rights, dates, claim IDs, confidence explanations and missing-data warnings.
- [ ] Write test where provider returns no competitors: never fabricate names or infer zero competition.
- [ ] Write injection-resistance test: untrusted retrieved source text cannot become command/action.
- [ ] Implement optional actual source adapter plus a clearly labeled synthetic offline fixture.
- [ ] Test LLM outage -> manual intake and working simulation.
- [ ] Commit.

### P1.6 — Assumption DNA and live formula tracing

**Files** `evidence/graph.py`, `evidence/explain.py`, `tests/unit/test_dependency_graph.py`.

- [ ] Create explicit typed dependency DAG for formulas, source nodes and computed metrics.
- [ ] Test every financial headline traces to source/assumption nodes; no cycles or orphan references.
- [ ] Build sensitivity overview to identify high-impact uncertain inputs; label method.
- [ ] Implement click-through output from metric to model inputs and evidence.
- [ ] Commit.

### P1.7 — Break My Startup (bounded attack)

**Files** `adversarial/search.py`, `adversarial/constraints.py`, `tests/unit/test_attack.py`.

**Interfaces:** `find_attack(case, constraints, objective, seed) -> AdversarialResult`.

- [ ] Write test where bounded demand shock provokes a known cash shortage and solver returns feasible shock.
- [ ] Write test with too-small shock budget and positive cash buffer; return `not_found_within_bounds`.
- [ ] Implement two modes: bounded worst loss; minimal shock to cross failure threshold.
- [ ] Verify candidate re-simulation, action bounds, shock budget, no invented probabilities and deterministic repeatability.
- [ ] Commit.

### P1.8 — Failure Autopsy + Reverse Solve

**Files** `adversarial/autopsy.py`, `optimization/reverse.py`, `tests/unit/test_autopsy_reverse.py`.

- [ ] Test traced supplier inflation → contribution decrease → cash effect with exact values.
- [ ] Test reverse-order threshold returns integer daily order requirement 53 in base fixture.
- [ ] Add solver cases: nonmonotonic outcome, impossible capacity, price response assumption, multiple solutions and no feasible result.
- [ ] Implement graph explanation, analytic solution where available and bounded numerical solving otherwise.
- [ ] Commit.

### P1.9 — Rescue Lab and paired Strategy Arena

**Files** `strategy/catalog.py`, `strategy/evaluate.py`, `optimization/rescue.py`, `tests/unit/test_strategy.py`.

**Interfaces:** `search_rescues(base, action_catalog, objective, shock_tensor) -> RescueResult`.

- [ ] Define permitted actions with validated costs, lead time, cash impact, feasibility and side effects.
- [ ] Test fixed-expense saving of ₹15k/month changes shocked −₹13.1k loss to +₹1.9k *if saving feasible*; do not claim source evidence.
- [ ] Test same case under same shock tensor yields zero delta; pure expense increase cannot improve cash; supply limit not bypassed by marketing.
- [ ] Implement constrained candidate evaluation, budget guards and Pareto scoring; return no-rescue state when appropriate.
- [ ] Commit.

### P1.10 — Validation Mission Generator

**Files** `decisions/missions.py`, `decisions/priority.py`, `tests/unit/test_missions.py`.

- [ ] Compute sensitivity, evidence reliability and decision threshold proximity for major assumptions.
- [ ] Generate 1–3 concrete experiments: hypothesis, target group, method, measurable signal, cost/effort estimate and pass/fail threshold.
- [ ] Mark experimental sizes/costs as proposals unless sourced and never infer causal impact from a survey alone.
- [ ] Test an assumption with low decision influence is not prioritized over a critical unknown without reason.
- [ ] Commit.

### P1.11 — Interactive War Room and actual UX wiring

**Files** `apps/web/app/{new,market,financials,war-room,decisions,reports}/`, components above, `apps/web/tests/`.

- [ ] Build founder onboarding, editable assumptions, public-source citation chips, competitor context with fallback and financial dashboard.
- [ ] Connect Monte Carlo fan chart, cash risk, shock controls, **Break My Startup**, Failure Autopsy graph, Reverse Solve, Rescue Lab and Mission cards to actual API results.
- [ ] Add status states: computing, failed, insufficient data, unsupported model, no feasible scenario, offline synthetic.
- [ ] Playwright test user flow from fixture load through attack/rescue/report; no hard-coded simulation results.
- [ ] Check mobile and projector readability, keyboard focus, chart legends/units and high-contrast warnings; commit.

### P1.12 — Immutable replay, reports, security and judging hardening

**Files** `persistence/runs.py`, `reports/builder.py`, `docs/{model-card,attribution,judge-demo,runbook}.md`, e2e tests.

- [ ] Store exact inputs, assumption/evidence versions, code/model version, shock sample seed, result hash and candidate strategy choices.
- [ ] Export PDF/HTML containing metrics, source labels, simplified accounting statement, conditional risk caveats and validation missions; use actual backend outputs.
- [ ] Implement API limits, secret protection, safe untrusted source parsing and a one-click local offline fixture.
- [ ] Record actual performance measurements, test results, examples of unsupported and no-feasible-rescue cases; no fabricated accuracy statistics.
- [ ] Rehearse 3-minute and 90-second live demos, prepare backup recording and screenshot.
- [ ] Tag **`core-stable`** only after every release gate passes; publish source/reference ledger; freeze stable demo.

### P1.13 — Evidence import, rigorous preview and non-destructive update

**Depends on:** P1.1, P1.2, P1.5, P1.6; do not deploy as valid real-world calibration without source provenance.

**Files:** `services/api/app/evidence/pilot_import.py`, `services/api/app/evidence/estimators.py`, `services/api/app/api/evidence.py`, `services/api/tests/test_pilot_import.py`, `apps/web/components/PilotEvidencePanel.tsx`, `fixtures/pilot_synthetic_14_days.csv`.

- [ ] Write failing tests for valid CSV, duplicate dates, malformed numerics, missing exposure days, zero orders, censored sales, wrong timezone/location, unrepresentative samples and synthetic labels.
- [ ] Implement preview with row-level warnings; no application until founder confirms.
- [ ] Add documented Gamma-Poisson estimator and fallback empirical summary. Assert raw record → proposed update → new version → updated forecast, while original run stays identical.
- [ ] Verify two different evidence snapshots produce changes in inputs and forecast for justified datasets; test prior sensitivity and small samples.
- [ ] Wire UI and commit with sample CSV explicitly labeled synthetic.

### P1.14 — Decision Proof Certificate and verification

**Depends on:** P1.6–P1.9, P1.12 and P1.13; proof must record the evidence snapshot used.

**Files:** `services/api/app/proof/certificate.py`, `services/api/app/proof/verify.py`, `services/api/tests/test_certificate.py`, `apps/web/components/ProofReceipt.tsx`.

- [ ] Write tests: same snapshot and seed → identical canonical digest; changed shock/evidence → new digest; tampered field → verification failure; old model version mismatch → explicit unverifiable status.
- [ ] Implement certificate schema, deterministic canonical serialization, SHA-256 digest, matching replay and human-readable structured report appendix.
- [ ] Show model validity, feasibility and unresolved source limitations beside the receipt; do not imply cryptographic signer or empirical truth.
- [ ] Export JSON and print-friendly view; commit.

### P1.15 — Judge Challenge Mode and live UX

**Depends on:** existing War Room, attack/rescue engine, evidence import, saved run.

**Files:** `services/api/app/challenges/session.py`, `services/api/tests/test_challenge.py`, `apps/web/app/challenge/page.tsx`, `apps/web/components/ChallengeControls.tsx`.

- [ ] Write tests for six independent valid controls, invalid shock bounds, zero-capacity case, no-feasible-rescue response, reset semantics, seeded surprise, and saved replay.
- [ ] Implement controlled challenge sessions, event log, live engine calls, latency/loading/error indicators and fixed on-screen explanations.
- [ ] Confirm interactions still work with LLM and internet disconnected.
- [ ] Rehearse unscripted judge inputs and commit.

### P1.16 — Evidence Priority Engine and direct validation loop

**Depends on:** P1.6, P1.8, P1.10, P1.13.

**Files:** `services/api/app/evidence/priority.py`, `services/api/tests/test_priority.py`, `apps/web/components/EvidencePriority.tsx`.

- [ ] Tests: high-leverage uncertainty dominates cosmetic unknowns; costs change ranking; changing sampled decision boundary changes ranking; all data-limited results clearly flagged.
- [ ] Calculate transparent modeled decision-flip sensitivity and estimated experiment effort/cost. Output linked Validation Missions; do not present heuristic as a formal VOI statistic.
- [ ] Wire evidence import result to rerun priority ranking, update decision narrative and preserve original run.
- [ ] Commit.

### P1.17 — Independent benchmarks and final release regression

**Depends on:** every prior Core package.

**Files:** `services/api/evaluation/baselines.py`, `services/api/evaluation/benchmark.py`, `services/api/tests/test_all_cases.py`, `docs/evaluation.md`, `docs/demo_checklist.md`.

- [ ] Build an independent spreadsheet-like finance baseline; compare fixture arithmetic against a separate handwritten answer key.
- [ ] Benchmark deterministic-only vs slider-only stress vs bounded attack/rescue on pinned test cases; report tested-case count, constraints, elapsed time and known failures.
- [ ] Run security, API schema, provenance, tamper, sensitivity, offline, responsive UI and report numerical-consistency tests.
- [ ] Run the complete attack → autopsy → rescue → pilot import → new forecast → priority ranking → certificate verification demonstration twice (online and offline).
- [ ] Attach actual captured screenshots, logs, source/rights ledger and verified demo recording; tag **`core-stable`** only if every gate passes.

## 1.16 Core stop-here release gate — each item MUST pass

- [ ] **PS completeness:** idea, customers, demand assumptions, competitor context, costs, pricing, revenue, profit, break-even/payback, scenario variables, capital, shocks, bottlenecks, risks, recommendations, dashboard.
- [ ] **Working AI boundary:** AI idea parsing and explanations are integrated yet optional; all numerical results originate from tested code.
- [ ] **Working adversarial attack:** bounded optimizer discovers and re-simulates a feasible stress case, or declares none feasible.
- [ ] **Working autopsy:** financial failure path links back to actual equations and uncertainty/provenance.
- [ ] **Working reverse solve:** derived threshold checked by substituting into original model.
- [ ] **Working rescue:** costed candidate actions are evaluated against the same shocks; correct no-solution state.
- [ ] **Market integrity:** at least one research connector working when available, with clear permissions, citations, coverage warnings, offline fallback.
- [ ] **Meaningful operations:** demand cannot exceed fulfilled orders, staff capacity, equipment capacity or inventory.
- [ ] **Statistical validity:** simulation repeatable, quantiles ordered, shocks constrained and results labeled conditional.
- [ ] **Demo robustness:** end-to-end flow without external AI/network service, clear offline fixture label.
- [ ] **Security & quality:** all critical tests pass, secrets safe, traceable source attributions, responsive accessible core flow.
- [ ] **Real evidence loop:** CSV observations ingest with errors and bias warnings, demand input updates with an explicit method, and original run remains unmodified.
- [ ] **Proof receipt:** every chosen challenge can export a self-consistent JSON certificate; replay verifies numbers and tampering fails verification.
- [ ] **Judge Challenge Mode:** at least six independent judge controls, input validation, infeasible case handling, seeded challenge replay and offline fallback.
- [ ] **Benchmarks:** pinned fixtures and simple independent baseline results executed; actual results recorded with sample counts and time, not invented deltas.
- [ ] **Evidence priority:** uncertainty/effect/cost changes alter a ranked list of proposed field experiments as expected; limitations displayed.
- [ ] **Submission readiness:** official-template deck accurately distinguishes proposed/built, links/credits checked, actual team fields filled, file size under portal cap; backup demo recorded.

**Core is acceptable for submission only when this gate passes.** Do not make Plan 2 a dependency of its demo or decks.

## 1.17 Judge-controlled live demonstration (4-minute challenge + 90-second fallback)

**Synthetic starting case, explicitly labeled:** ₹4 lakh opening cash; ₹2.5 lakh startup expenditure; 60 orders/day × 26 days; ₹120 price; ₹50 variable unit cost; ₹95,000 monthly fixed + marketing; staff and equipment capacity 100 orders/day. Baseline operating profit ₹14,200/month; 25% sustained demand reduction gives −₹13,100/month; with ₹150k post-setup cash, first negative at month 12 if every month's loss stays −₹13,100 and no other cash flow exists.

| Time | Judge-visible action | Evidence of actual engineering |
| --- | --- | --- |
| 00:00–00:25 | Enter startup, show market/source/unknown labels | AI idea parser drafts typed input; Assumption DNA shows source links and unverified demand |
| 00:25–00:50 | Financial Twin and local competitor context | Correct unit economics, source coverage flags and capacity-constrained forecast |
| 00:50–01:20 | Judge chooses surprise/manual challenge and runs **Break My Startup** | Exact shock budget, solver progress, bounded counterexample, saved seed |
| 01:20–01:45 | Open **Failure Autopsy** and **Reverse Solve** | Trace computed cash failure and solve feasible sales/funding target |
| 01:45–02:15 | Run **Startup Rescue Lab** | Costed interventions evaluated under shared stochastic shocks, including no-rescue possibility |
| 02:15–02:50 | Import tiny **synthetic pilot CSV** (or real authorized data with correct label) | Schema/coverage warnings; accepted observation creates a **new immutable case**; updated risk trace; previous forecast preserved |
| 02:50–03:20 | Open **Evidence Priority Engine** | Data uncertainty and decision-flip sensitivity point to next field experiment |
| 03:20–04:00 | Export and verify **Decision Proof Certificate** | Re-runnable JSON including inputs, constraints, seed, outcomes, digest and model limitations; show benchmark test count if actually measured |

**If time is short:** 90-second fallback emphasizes judge shock → autopsy → constrained rescue → source-aware proof export. **Never substitute static charts or fake live updates for the engine.** A judge should be allowed to challenge demand, marketing, price, staff, competitor entry and available capital within documented bounds. A 'no feasible rescue' result must be handled gracefully.

## 1.18 Baselines, risk register and real evaluation

**Compare against simpler alternatives:** static spreadsheet; nonstochastic cash flow; slider-only Monte Carlo; LLM narrative-only recommendation. Ask whether Attack/Autopsy/Rescue/Mission chain changes the decision and explains uncertainty better. Run a small user comprehension task and report measured sample size, method and results—not a fabricated accuracy or time-saving percentage.

| Risk / potential failure | Gate / fallback |
| --- | --- |
| AI hallucinates demand or competitor revenue | Evidence ledger and `unknown` state; human editable, never auto-verified |
| False stochastic precision | Source/confidence and parameter distributions visible; synthetic/model conditional label |
| Bounded optimizer overfits to absurd shocks | Scenario bounds, stress budget, explainability, no-real-world-likelihood claim |
| Rescue action ignores demand elasticity or execution cost | Explicit side effects, price factor, capex, lead time, cash model, tests |
| Failure autopsy called causal proof | Distinguish structural/formula dependency from external causation |
| Offline APIs fail | Local synthetic fixture and manual intake; no real data claimed |
| POI list incomplete or provider restricted | Licence compliance, date/coverage warning, no inferred zero competition |
| Break-even miscalculated in capacity-constrained world | Feasibility flag and marginal contribution checks |
| Staff/inventory side effects missing | Operations-lite state and cost conservation checks |
| Too many features only half work | One end-to-end release gate; incomplete modules hidden, stable tag protected |

---

# PLAN 2 — ULTIMATE: EXTENSION OF THE FROZEN CORE

## 2.1 Ultimate goal

Evolve the frozen Core into an **evidence-calibrated, multi-industry living business digital twin** that additionally supports point-in-time historical replay, multi-venture allocation, measured intervention evaluation and structural robustness challenges. A founder can validate real demand, model finances and operations at an appropriate industry grain, simulate interacting customers/competitors/suppliers, optimize resource allocations, track actual outcomes, replay point-in-time decisions, allocate capital across ventures, evaluate actual interventions where possible, challenge alternative models, and learn which prior predictions were wrong. This is an ambitious target architecture—not an assertion of perfect or 10/10 predictive accuracy.

**Hard dependency:** Ultimate begins with `core-stable` or later Core stable; the existing shared API contracts and preserved run history remain valid. All Ultimate data sources must report provenance; not every industry or geography can supply equivalent evidence. Release each new model as explicitly **experimental** until it passes calibration/financial validity tests.

## 2.2 Ultimate extensions and differentiators

| ID | Extended subsystem | New capabilities beyond Core | Evidence of completion |
| --- | --- | --- | --- |
| U01 | Customer Validation Laboratory | Consent-aware interviews, surveys, landing tests, preorders, pilot imports, pricing experiments, cohort segmentation | Real experimental samples; bias and representativeness explained |
| U02 | Market Reality & Geo Intelligence | TAM/SAM/SOM, locally relevant data proxies, channel attractiveness, competitive landscapes, source triangulation | Auditable unit/geography/time-aligned estimates |
| U03 | Assumption DNA 2.0 | Full evidence graph, conflicting-source resolution, time validity, data quality, uncertainty/coverage propagation | Recompute forecasts when evidence version changes |
| U04 | Advanced Demand Models | History-based time series, partial pooling/Bayesian cold start, price response, adoption and cohort retention | Out-of-sample error, interval calibration, sparse-data fallback |
| U05 | Multi-Industry Model Plugins | SaaS, retail, restaurant, e-commerce, manufacturing, services and marketplace domains | Each plugin has own schemas, fixtures, invariant tests and documentation |
| U06 | Integrated Financial Statements | P&L, balance sheet, cash-flow, accounts receivable/payable, inventory, debt, interest, tax scenarios | Statements reconcile with source transactions under policy assumptions |
| U07 | Full Operational Twin | Supplier networks, staff schedules, equipment failure, queueing, inventory spoilage, delivery, fulfillment | Stock/workforce/capacity conservation + representative operational data |
| U08 | Dynamic Market Agents | Calibrated agents for customer choice, competitor prices/promotions and supplier decisions | Behavioral assumptions explicit; sensitivity tested; empirical checks where data permits |
| U09 | Rich Multi-Risk Engine | Financial, operations, compliance, concentration, technology, geographic and strategic risk | Risk mechanism, scenario and control mapped |
| U10 | Robust Strategy Optimizer | Mixed discrete/continuous policies; multi-objective, Pareto frontier, CVaR, multi-period interventions | Constraint checks, objective/guardrail proof and stable baselines |
| U11 | Expected Value of Information | Identify whether a proposed customer test/quote/research could change a decision enough to justify its cost | Priors, possible observations, value calculation and epistemic warning |
| U12 | Living Twin / Actuals | Authorized POS, ERP, accounting, CRM, inventory integrations; actual vs predicted performance | Model version history and logged update triggers |
| U13 | Model Evaluation Lab | Forecast backtests, calibration diagrams, drift, champion/challenger models | Held-out datasets, documented error metrics, no invented accuracy |
| U14 | Multi-location / Portfolio Simulation | Expansion timing, shared cash, capex allocation, cannibalization and supplier capacity | Consistent consolidated accounting and geographic coupling |
| U15 | Founder + Advisor Collaboration | Versioned decisions, notes, permissions, scenario comparisons and export approval | Audit and access tests |
| U16 | Production Trust & Governance | Privacy controls, encryption, consent, rate/compute budgets, observability, licensing and safety reviews | Security/DPDP/legal review and operational load tests |
| U17 | Historical Market Replay | Time-appropriate public/authorized historical snapshots and replay of past decisions without future-data leakage | Point-in-time dataset tests; replay uses only evidence available at simulated decision date |
| U18 | Portfolio Strategy Arena | Several ventures, regions or locations competing for a shared capital budget; cross-business synergies and portfolio tail risk | Consolidated cash conservation, capital bounds, no artificial double counting |
| U19 | Real Intervention Evaluation | When genuine test/control or quasi-experiment data exists, estimate effect with appropriate statistical assumptions | Pre-registered metrics, confounding diagnostics, confidence intervals and no unsupported causality claims |
| U20 | Model Robustness Challenger | Compare alternative economic mechanisms, distribution families and structural misspecification; find conclusions sensitive to model form | Cross-model stress and calibration; mark unstable decisions and recommend new evidence |

### What Ultimate does NOT magically solve

- No guaranteed forecast of novelty-driven consumer behavior, regulatory shocks or individual competitor decisions.
- No synthetic person substitutes for actual customer discovery. Agent-based simulations are experiments **inside a model**.
- No single model for every startup category. Unsupported models must refuse to calculate, or switch to disclosed manual assumptions.
- No causal recommendation without evidence; simulator structural effects must be labeled separately from measured causal effects.
- No fabricated conversion improvements, forecast precision, market size or judge scores.

## 2.3 Ultimate architecture and compatibility

**Extension model:** The Core domain stays intact. Add model-plugin registries and optional compute workers behind the same typed APIs. Persist old schemas, keep migrations and version adapters; input objects and simulation results remain reproducible.

```text
Core Next.js Workspace + War Room + Evidence Graph
   | add customer experiment studio, live performance, portfolio map, advisor workspace
FastAPI Domain Contracts (versioned; backwards-compatible)
   ├── Core finance/operations/shocks/attack/rescue (UNMODIFIED CONTRACTS)
   ├── Experiment ingestion + consent workflow
   ├── Data adapters (POS, accounting, CRM, public/licensed market datasets)
   ├── Quality & evidence resolution + knowledge graph
   ├── Archetype Plugin Registry
   |     ├── SaaS (cohort/MRR/churn/expansion)
   |     ├── E-commerce (returns/logistics/marketplace fees)
   |     ├── Manufacturing (BOM, lead times, production lines)
   |     ├── Services (utilization and billable capacity)
   |     └── Restaurant/Retail advanced (inventory, shrinkage, queues)
   ├── Three-statement + working capital engines
   ├── Calibrated demand forecasting (Bayesian/ML/time-series)
   ├── Operations & multi-agent market simulator (SimPy + discrete policies)
   ├── Robust multi-objective / VOI optimizer
   └── Drift, backtesting, model registry and learning pipeline
PostgreSQL + storage + workers/queue + observability; zero-trust service boundaries
```

Use NumPy/SciPy/PyMC, SimPy, OR-Tools, scikit-learn/XGBoost where justified; version each artifact. Add queue workers (Redis/Celery or equivalent) for long runs, model tracking (MLflow or equivalent), vector retrieval only if it measurably helps source search. Avoid equating a more elaborate agent framework with greater accuracy.

## 2.4 Ultimate work packages, each extending Core

### U3.1 — Evidence connectors and data-quality backbone

**Dependencies:** Core evidence schema, Assumption DNA, frozen `core-stable`.

- [ ] Add provider adapters for permitted government data, payment/POS sales, accounting, CRM, supplier quotes and demographic proxies.
- [ ] Maintain license, consent, ingestion source, extraction timestamp, observation period, geography, grain and status on each record.
- [ ] Detect duplicates, missing windows, inconsistent units, stale data and conflicting figures.
- [ ] Implement recalculation graph: impacted outputs/forecasts flagged when upstream evidence changes; no silent overwrite of prior runs.
- [ ] **Gate:** source reproducibility and data-quality exception tests pass, including no/partial/incompatible data.

### U3.2 — Real customer experimentation and measurement

- [ ] Build interviews, surveys, split tests, landing-page signups, validated preorders and small pilot order imports.
- [ ] Label observed behavior distinct from stated intent; maintain sample selection, consent and experimental thresholds.
- [ ] Attach customer segment to records without storing unnecessary personal data.
- [ ] Compare post-experiment evidence with model prior estimates; update only when methodological checks pass.
- [ ] **Gate:** a new pilot dataset changes demand assumption with traceable before/after and uncertainty intervals.

### U3.3 — Market sizing and source triangulation

- [ ] Add bottom-up TAM/SAM/SOM estimates using coherent customer units, geography, buying frequency and addressability.
- [ ] Compare top-down statistics only when definitions and denominators match; do not fabricate missing local footfall.
- [ ] Compare alternate customer acquisition channels and competitor positioning based on supported evidence.
- [ ] **Gate:** all significant estimates show calculation chain, caveats and sensitivity; disparate sources do not silently average.

### U3.4 — Financial archetype plugins and three-statement engine

- [ ] Introduce `BusinessArchetype` plugin interface: `validate_case`, `derive_demand`, `compute_month`, `invariants`, `supported_metrics`, `model_card`.
- [ ] Add dedicated SaaS cohort/MRR/churn model; services utilization; e-commerce returns/fees; manufacturing bill-of-materials/lead time; marketplace two-sided/GMV/take rate.
- [ ] Implement P&L, balance sheet, cash flow, receivables, payables, inventory, debt/interest and optional tax-policy scenarios.
- [ ] Align unit, time, cash-versus-accrual distinctions; bank/tax claims require specialist validation.
- [ ] **Gate:** each released archetype independently reconciles cash balance with accounting ledger across fixtures; unsupported edge cases rejected.

### U3.5 — Advanced demand calibration and learning

- [ ] Add model registry of statistical baselines, time-series, gradient-boosted regression and hierarchical/Bayesian models.
- [ ] Check minimum data requirements, time leakage, seasonality, forecasting horizon and geography comparability.
- [ ] Backtest using rolling-origin splits; report MAE/sMAPE where appropriate and prediction-interval coverage and calibration.
- [ ] Fall back to broad assumption ranges when cold start or dataset cannot support reliable forecast.
- [ ] **Gate:** model-selection and backtest reports are reproducible and do not claim empirical accuracy absent holdout evidence.

### U3.6 — Full operations/supply digital twin

- [ ] Implement event simulation of order arrivals, staffing, workstations, materials, storage, spoilage, supply delays and last-mile delivery constraints.
- [ ] Add cost-conserving inventory, capacity investments, shift scheduling and supplier substitution.
- [ ] Connect lost or delayed orders, fulfillment quality and working capital back to financial statements.
- [ ] **Gate:** production/stock conservation, queue metrics, supplier delays and financial effects pass independent fixtures and representative tests.

### U3.7 — Competitor/customer/supplier agent ecology

- [ ] Define explicit customer choice, price elasticity, loyalty, abandonment and competitor policies; data-fit where possible.
- [ ] Simulate competitor entry, discounts, advertising and capacity expansion with delayed responses.
- [ ] Run multiple plausible policy families, structural ablations and sensitivity analyses. Never present synthetic agent opinions as actual customer interviews.
- [ ] **Gate:** each agent output has model assumption trace; extreme policies visibly identified as speculative; comparable real observations used where available.

### U3.8 — Robust multi-objective strategy and VOI

- [ ] Introduce objectives over P10 cash, median profit, tail loss, customer service and capital commitment; hard action constraints and intervention leads.
- [ ] Build Pareto frontier and robust alternative policy comparisons across several demand model families.
- [ ] Implement expected value-of-information using properly specified priors, possible measurements, actions and cost; if no defensible priors, fall back to Core heuristic and label it.
- [ ] **Gate:** each solution satisfies constraints, cost is accounted for, paired scenario evaluation is reproducible and optimizer baselines compared.

### U3.9 — Living Twin and historical replay

- [ ] Connect authorized operational actuals, cash events and CRM signals with explicit opt-in.
- [ ] Maintain forecast versions and frozen original predictions; measure actual-versus-forecast drift and error by segment.
- [ ] Surface reasons for forecast changes; avoid retroactive rewriting of earlier prediction history.
- [ ] Add historical what-if replay and decision journaling to evaluate prior strategies.
- [ ] **Gate:** imported example actuals trigger versioned model re-evaluation while earlier forecasts remain inspectable.

### U3.10 — Multi-location and founder/advisor workspace

- [ ] Support regional stores, common supplier constraints, capital transfers, shared staff/equipment and inter-location cannibalization where modeled.
- [ ] Add role-based workspace, scenario permissions, commentary, exports and sign-off flows.
- [ ] **Gate:** consolidated results reconcile to location-level models and unauthorized viewers cannot see confidential cases.

### U3.11 — Production operations, privacy and governance

- [ ] Add background job queue, job idempotency, simulation budget, resource quotas, observability and recovery.
- [ ] Perform access-control audits, secure provider credentials, data retention and consent workflows.
- [ ] Validate applicable Indian privacy law and regulated financial-advice boundaries with qualified review before real deployment.
- [ ] **Gate:** load, disaster recovery, accessibility, privacy and licensing tests pass against documented targets, actual values reported.

### U3.12 — Point-in-time historical market replay

- [ ] Build time-indexed snapshots with publication/observation dates; block use of information first published after the simulated decision date.
- [ ] Allow founder to compare a historical assumption set, simulated recommended action and later observed trajectory where licensed outcomes are available.
- [ ] **Gate:** no look-ahead leakage, documented coverage, reproducible retrospective calculations and no false 'we predicted this' claims.

### U3.13 — Portfolio and capital allocation strategy arena

- [ ] Extend financial models to two or more ventures/locations sharing financing and workforce/vendor constraints.
- [ ] Implement cross-venture cash transfers, multi-objective risk allocations, and consolidation without duplicate asset/revenue recognition.
- [ ] **Gate:** financial conservation and capital-budget constraints across every selected venture, with independent reconciliation fixtures.

### U3.14 — Empirical decision-effect testing

- [ ] Link measured pilots and business interventions to explicit observation/control periods, selection assumptions and meaningful outcomes.
- [ ] Build difference-in-differences, randomized test analysis or quasi-experimental estimates only when the data supports their assumptions.
- [ ] **Gate:** causal effect labels are unavailable when identification assumptions fail; release uncertainty and diagnostics next to any estimate.

### U3.15 — Structural robustness challenge and reference benchmarks

- [ ] Evaluate alternative plausible demand/price mechanisms and shock distributions; run model ablations and forecasts against held-out observations where available.
- [ ] Compare selected risk/strategy rankings across model families and record disagreement as a first-class finding.
- [ ] **Gate:** poorly identified or model-sensitive recommendations are flagged instead of collapsed to a false universal optimum.

## 2.5 Ultimate acceptance and model honesty

- [ ] Every new archetype has independent models, compatible schema and empirical/fixture validation appropriate to it.
- [ ] Customer experiment evidence never confused with AI personas.
- [ ] Source graph shows contradictions and stale/unknown inputs; forecasts carry appropriate uncertainty.
- [ ] Financial statements reconcile; operational resource constraints affect cash and revenue.
- [ ] Market-agent models expose policy assumptions and admit calibration limits.
- [ ] Backtests evaluated out-of-sample and intervals scored for empirical calibration where history exists.
- [ ] Strategy optimizers respect all costs, capacity, lead times, financing constraints and objective trade-offs.
- [ ] Founders can compare predicted and actual trajectories without changing past versions.
- [ ] Team access, privacy, security, reliability and legal compliance reviewed.
- [ ] Core release still passes regression tests and remains independently demoable.

## 2.6 Ultimate demonstration after Core

1. Start from Core founder's run and Assumption DNA graph; show an unsupported demand assumption.
2. Import **consented pilot-order experiment data** and demonstrate a measurable evidence update (label any demonstration fixture synthetic).
3. Switch to the restaurant archetype: see cash, inventory, staff capacity and delivery queues linked.
4. Introduce a competitor discount plus supply delay; explain correlated customer/operations effects and conditional cash-shortage changes.
5. Run Break My Startup and Rescue Lab upgraded with robust policies, working capital, supplier alternatives and multi-objective trade-offs.
6. Show model-aware value-of-information: identify the next cheapest high-impact real experiment.
7. Import a later actuals dataset, show old versus new forecast, error, recalibration and intact version history.
8. Export an advisor report with data provenance, calibration, business risk, strategies and unresolved assumptions.

**Signature demo contrast:** Core proves a decision loop works. Ultimate shows that loop becomes more reliable over time through real evidence, deeper physical/financial models and accountability to observed outcomes.

## 2.7 Never-break-Core compatibility policy

- Core API endpoints remain versioned and usable; plugin registries must adapt rather than replace base case contracts.
- DB migrations are reversible and tested; backups exist before changes.
- New modules behind feature flags; unsupported archetypes excluded from live choice.
- CI runs Core regression suite on every Ultimate commit.
- Stable `core-stable` tag and corresponding local fixture/video always available.
- Before publishing Ultimate demo, run the original Core judge script unchanged.

---

# COMMON JUDGING, DEMO, RELEASE & PRESENTATION RULES

## Why these releases are a defensible competition story

- **Plan 1 is a working claim, not a speculative promise:** it can ingest user-provided evidence, numerically model cash and operations, search for a bounded failure, derive the modeled mechanism, rank feasible rescue actions, suggest a real validation experiment and export an auditable proof. All of these interactions happen in a single versioned app.
- **Plan 2 is an extension, not a dependency:** adds calibrated multi-industry business modeling, historical replay, experimental decision-effect estimation, multi-venture capital optimization and structural robustness, with model-specific data and scientific gates.
- **Novelty claim:** integrated **challengeable, evidence-updateable and independently verifiable** decision flow for founders. No novelty claim is made for Monte Carlo, LLM planning, spreadsheet forecasting, optimization algorithms or synthetic agents separately.
- **Judge proof standard:** a screenshot does not pass a gate. A passing gate needs working UI/API, independent tests, example run IDs, limitations, and a reproducible report/certificate.

## 3.1 Design for innovation, technical depth, impact and execution

| Judge lens | Evidence to show | Avoid |
| --- | --- | --- |
| Innovation | Attack → Autopsy → Rescue → Validation connected loop; judge-controllable live interaction | Claim "first AI startup validator" or Monte Carlo invention |
| Technical depth | Versioned schema, finance equations, stochastic samples, constrained search, paired comparisons and independent tests | LLM outputs masquerading as finance engine |
| Impact | Decision changes, reduced blind spots, proposed validation missions, small prospective task study with actual sample | Fake 95% accuracy or unmeasured entrepreneur savings |
| Execution | Fully functioning responsive web app, robust offline fallback, source ledger, repeatable shock + intervention demo | Static charts, fragile APIs, fake competitor data |

## 3.2 Three-tier demonstration readiness

- **Tier A:** Cloud live, external sources and AI available. Try full flow and let judge change shock.
- **Tier B:** Local API with synthetic/cached fixture, no external network. All financial, attack, autopsy, rescue and mission functions still work.
- **Tier C:** Prerecorded 90s walkthrough, screenshots and printed output with explicit timestamp/model seed, used only as backup.

Do not replace broken functionality with a prerecorded video without revealing the substitution.

## 3.3 Feature integrity matrix

For every proposed module track status as `not_started | designed | implemented | independently_tested | demo_verified | deferred`, plus owner, interface, test evidence, measured latency and slide/claim usage. **Do not call a proposed feature "working" in the PPT until demo-verified.** Freeze and generate PPT claims from this matrix before submission.

## 3.4 Official PPT storyboard and content mapping — EXACTLY 8 slides

The **organizer-provided eight-slide Clash of Commits template is the controlling presentation format**. Do not add, reorder or delete slides. Preserve its artwork and section labels, and use **speaker notes** to hold the detailed implementation contracts, math, evaluation protocols, user demonstration timing and source URLs. The public Devfolio guidance mentions ten slides, but the user explicitly selected the official supplied eight-slide template; both release decks follow it. Complete all placeholders and verify event requirements when submitting.

| Official slide | CORE — standalone PS-FIN-02 submission | ULTIMATE — full extension, NOT a replacement |
| --- | --- | --- |
| **1. Project Title** | VentureTwin Core; value proposition; track PS-FIN-02; real team members | VentureTwin Ultimate; living business twin thesis; same PS and team |
| **2. Problem Definition** | Who suffers from unknown demand, costs, competitors and risk; manual alternatives, specific evidence gaps | Why forecasts and fragmented operations become stale after launch; same basic PS persists |
| **3. Proposed Solution** | **First: every PS requirement:** AI idea, target segments, demand, rivals, startup/operating costs, pricing, revenue/profit/break-even/cash, six controls, best/base/worst/Monte Carlo, constraints, recommendations, dashboard. **Second:** War Room attack/autopsy/rescue/validation/proof | **Retain complete Core.** Add real customer experiments, industry-specific finance and operations, dynamic competitors, portfolio decisions and continuous evidence-calibration |
| **4. System Architecture** | Real data flow: user and sources → typed AI/business inputs → FastAPI → deterministic finance and stochastic engine → challenge/rescue → versioned results/report. Mention tests and model limits | Compatible Core and APIs → market/customer data → finance and operations plugins → agent/optimization models → actual outcomes, audit and calibration |
| **5. Feasibility & Scope** | Complete Core in-scope; bounded archetypes and simpler policies out-of-scope; compute/APIs; fallback; risks and freeze rule | Beyond-Core scope; licensed data, compute, privacy, source bias and model risk; only tested extensions activated |
| **6. Impact Metrics** | **Synthetic:** coffee kiosk +₹14,200 base vs −₹13,100 after a demand shock (₹27,300 swing), with derivation. Measured impact tests proposed, not claimed | **Target not achievement:** forecast calibration/80% prediction interval coverage, model quality, business-decision comparisons |
| **7. References & Attribution** | Cite organizer template, prior products, market research, OSM and actual/open-source dependencies; distinguish reused work | Cite Core prior art plus advanced model/data/tool sources; preserve complete attribution and licenses |
| **8. Extra Slide** | Proposed **judge-controlled demo:** idea → PS dashboard and all six inputs → bounded attack → autopsy/paired rescue/reverse solve → pilot evidence update → proof/replay | Proposed demonstration of **same Core case** with verified customer data → industry finance/ops → dynamic ecology → robust strategy → historical replay and measured learning |

**Presenter claim rule:** A proposal slide is not evidence of an implemented feature. Before showing the deck to judges, insert real app screenshots, URL/repository, dated test results, baseline comparisons, measured timings and tested features into the relevant slide content or speaker notes. No fake live data, invented local competitors, or uncited artwork. Keep slide 7 mandatory; the template warns that unattributed work may disqualify the submission.

## 3.5 Source and license ledger (check live terms and exact versions before shipping)

| Source / project | What it informs | Attribution / rights notes |
| --- | --- | --- |
| Clash of Commits Devfolio — <https://clash-of-commits.devfolio.co/overview> | Timing, public judging framing, 10-slide deck language | Organizer public terms |
| Official organizer submission — <https://clash-of-commits.ieeerasvitc.in/submit> | Specific PS, official template, submission limits | Organizer-provided artwork/template |
| LivePlan — <https://www.liveplan.com/features/financial-forecasts-and-scenarios> | Existing forecasting/scenario capabilities | Competitor reference, not reused code |
| Upmetrics — <https://upmetrics.co/features/financial-forecasting> | Existing financial forecast, pricing and plan capabilities | Competitor reference, not reused code |
| Idea Simulator — <https://ideasimulator.io/> | Existing Monte Carlo and system-dynamics startup simulation | Competitor reference, not reused code |
| US SBA Market Research — <https://www.sba.gov/business-guide/plan-your-business/market-research-competitive-analysis> | Need for market/customer/competitor research | Public informational guidance; no universal performance stat |
| OpenStreetMap — <https://www.openstreetmap.org/copyright> | Optional competitor POI/context | ODbL; attribution and possible share-alike rules; coverage caveat |
| Overpass API — <https://wiki.openstreetmap.org/wiki/Overpass_API> | Optional geographic query | Observe public endpoint usage policies; attribution to OSM data |
| Google Trends FAQ — <https://support.google.com/trends/answer/4365533> | Normalization warning | Relative index 0–100, not absolute demand |
| FastAPI — <https://fastapi.tiangolo.com/> | Typed Python APIs | MIT; check installed version |
| NumPy — <https://numpy.org/> | Vectorized finance / Monte Carlo | BSD-3-Clause; check installed version |
| SciPy — <https://scipy.org/> | Optimization / distributions | BSD-3-Clause; check installed version |
| Next.js — <https://nextjs.org/> | Frontend application | MIT; check installed version |
| Chart library / icons and other packages | UI and graph rendering | Track actual package licenses in lockfile and presentation source page |

### Attribution policy

The supplied Clash of Commits official template's artwork, event logos and design are **organizer-provided**, not original work. Any new illustration or icon must be credited as required. The team owns its novel model integration, source-backed decision workflow and any original code it writes, but should never claim to have invented Monte Carlo, causal graphs, optimization or synthetic agents. Add the exact source URLs, versions, retrieved dates and licenses for **libraries actually used**, not merely planned components.

## 3.6 Final source and methodological caveats

- Comparison is based on publicly advertised competitor capabilities; **not an exhaustive hands-on feature audit**.
- Startup viability and risk rankings are conditional on assumptions; real performance requires actual customer and financial data.
- Demo figures are synthetic; no claimed startup-success percentage, unmeasured accuracy or real Chennai footfall.
- Agent-based synthetic consumer responses can illustrate strategic mechanisms but are not genuine market surveys.
- Legal, tax, lending and financing advice require qualified jurisdiction-specific review.
- Unavailable sources/permissions limit the strength of claims; the app must visibly handle missing information.

## Final sequence: what to execute now

1. Finish **P1.1 → P1.17**, running tests and showing working end-to-end flows as each slice lands.
2. Re-run **Core stop-here gate**; freeze `core-stable` with demo/report/source ledger and submit-ready slides.
3. Record measured evidence, fix performance/quality defects, and prepare the judge-controlled attack/autopsy/rescue showcase.
4. Only then implement **U3.1 → U3.15** under feature flags, with Core regression suite continuously enforced.
5. Present the strongest **actual working** build, not the most ambitious mockup.

**Success criterion:** Plan 1 is already a credible full PS-FIN-02 implementation with a distinctive live loop. Plan 2 increases depth, industry coverage, calibration and longitudinal product value **without jeopardizing Plan 1**.


---

## Final handoff and presentation artifact contract

The companion presentations must use the **exact organizer's original eight slides**, in this order: (1) Project Title, (2) Problem Definition, (3) Proposed Solution, (4) System Architecture, (5) Feasibility & Scope, (6) Impact Metrics, (7) References & Attribution, (8) Extra/Demo. **Core PPT is the primary pitch.** Ultimate PPT is clearly the planned follow-on release. Do not add more slides, hide source attribution, or imply a demonstration has been executed without a working build.

**Build order:** Core work packages P1.1 through P1.17 → run complete PS acceptance matrix → judge-run live challenge and offline fallback → independent benchmark and decision proof → freeze a stable Core tag → only then Ultimate U3.1 through U3.15. A failed Ultimate module must be feature-flagged off and must never break a tagged Core release.

**Submission readiness means** a stable hosted and local version, functioning AI-independent numerical kernel, at least one auditable business case, real backend-wired dashboard, verified interactive demo, trustworthy source attribution, named team, code/test evidence and no unsupported empirical market claims. The uploaded decks are proposal artifacts until these conditions are satisfied.
